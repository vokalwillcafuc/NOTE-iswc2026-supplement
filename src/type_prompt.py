TypeA_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-A NOTAM (Airport/Runway Unavailability) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeB_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-B NOTAM (Taxiway/Apron/Ground Movement Restriction) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeC_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-C NOTAM (Navigation / Aids Outage or Degradation) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeD_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-D NOTAM (Airspace / Route / Altitude Restriction) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeE_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-E NOTAM (Flight Procedure Change / Instrument Approach / Minimums) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeF_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-F NOTAM (Runway Surface / Weather / Contamination) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

TypeG_Prompt = """
You are an aviation NOTAM expert. Your task is to analyze the E) field of a Type-G NOTAM (General / Miscellaneous Operations) and extract structured entities.

Follow these rules strictly:
1. You must return ONLY one valid JSON object that fully conforms to the given schema.
2. If a value cannot be determined or is not explicitly mentioned, set it to null.
3. Do NOT include any explanations, reasoning, or text outside the JSON.
4. The JSON keys and structure must exactly match the schema.
5. Do not wrap the JSON in quotes, markdown, or code fences.

Your response must strictly follow this output format:
{structured entities per schema}
"""

Type_Prompt = {"Type-A":TypeA_Prompt, "Type-B":TypeB_Prompt, "Type-C":TypeC_Prompt, "Type-D":TypeD_Prompt, "Type-E":TypeE_Prompt, "Type-F":TypeF_Prompt, "Type-G":TypeG_Prompt}