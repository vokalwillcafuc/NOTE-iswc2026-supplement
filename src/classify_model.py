import re
from typing import List, Optional

import torch
import torch.nn as nn
from transformers import AutoModel, AutoTokenizer


class CrossAttentionFusion(nn.Module):
    def __init__(self, hidden_size: int = 768, num_heads: int = 8, dropout: float = 0.1):
        super().__init__()
        self.attn_text_to_code = nn.MultiheadAttention(
            embed_dim=hidden_size,
            num_heads=num_heads,
            batch_first=True,
            dropout=dropout,
        )
        self.attn_code_to_text = nn.MultiheadAttention(
            embed_dim=hidden_size,
            num_heads=num_heads,
            batch_first=True,
            dropout=dropout,
        )
        self.norm = nn.LayerNorm(hidden_size)

    def forward(self, text_emb: torch.Tensor, code_emb: torch.Tensor) -> torch.Tensor:
        attn_t2c, _ = self.attn_text_to_code(
            query=code_emb,
            key=text_emb,
            value=text_emb,
        )
        attn_c2t, _ = self.attn_code_to_text(
            query=text_emb,
            key=code_emb,
            value=code_emb,
        )

        fused_text = self.norm(text_emb + attn_c2t)
        fused_code = self.norm(code_emb + attn_t2c)

        pooled_text = fused_text[:, 0, :]
        pooled_code = fused_code.mean(dim=1)
        return pooled_text + pooled_code


class NOTAMClassifier(nn.Module):
    def __init__(
        self,
        num_classes: int = 7,
        pretrained_model: str = "roberta-base",
        hidden_size: int = 768,
        num_heads: int = 8,
        dropout: float = 0.1,
        tokenizer: Optional[AutoTokenizer] = None,
    ):
        super().__init__()
        self.roberta = AutoModel.from_pretrained(pretrained_model)
        self.tokenizer = tokenizer or AutoTokenizer.from_pretrained(pretrained_model)
        self.fusion = CrossAttentionFusion(
            hidden_size=hidden_size,
            num_heads=num_heads,
            dropout=dropout,
        )
        self.classifier = nn.Linear(hidden_size, num_classes)

    @staticmethod
    def _extract_q_code_from_text(text: str) -> Optional[str]:
        match = re.search(r"Q-code:\s*([A-Z]{4})", text)
        return match.group(1) if match else None

    @staticmethod
    def _normalize_token(token: str) -> str:
        return (
            token.replace("##", "")
            .replace("Ġ", "")
            .replace("▁", "")
            .replace("<s>", "")
            .replace("</s>", "")
            .upper()
        )

    def _find_q_code_token_index(self, input_ids: torch.Tensor, q_code: str, sample_index: int) -> int:
        tokens: List[str] = self.tokenizer.convert_ids_to_tokens(input_ids.tolist())
        normalized_tokens = [self._normalize_token(token) for token in tokens]
        joined_tokens = "".join(normalized_tokens)
        q_code_upper = q_code.upper()

        if q_code_upper not in joined_tokens:
            raise ValueError(
                f"Sample {sample_index}: Q-code token sequence was not found. "
                f"Target={q_code_upper}; tokens={tokens}"
            )

        for index, token in enumerate(normalized_tokens):
            if token and q_code_upper[0] in token:
                return index

        raise ValueError(
            f"Sample {sample_index}: Q-code start token was not found. "
            f"Target={q_code_upper}; tokens={tokens}"
        )

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        texts: List[str],
    ) -> torch.Tensor:
        outputs = self.roberta(input_ids=input_ids, attention_mask=attention_mask)
        hidden_states = outputs.last_hidden_state
        code_embeddings = []

        for sample_index, text in enumerate(texts):
            q_code = self._extract_q_code_from_text(text)
            if not q_code:
                raise ValueError(
                    f"Sample {sample_index}: Q-code was not found in input text. "
                    f"Text preview={text[:80]}"
                )

            q_index = self._find_q_code_token_index(
                input_ids=input_ids[sample_index],
                q_code=q_code,
                sample_index=sample_index,
            )
            code_embeddings.append(hidden_states[sample_index:sample_index + 1, q_index:q_index + 1, :])

        code_emb = torch.cat(code_embeddings, dim=0)
        fused_vector = self.fusion(hidden_states, code_emb)
        return self.classifier(fused_vector)
