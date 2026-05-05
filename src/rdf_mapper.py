from __future__ import annotations
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from rdflib import Graph, Literal, Namespace, RDF
from rdflib.namespace import OWL


JSONDict = Dict[str, Any]


class DynamicNOTAMRDFMapper:

    NS = Namespace("http://www.semanticweb.org/notam-dynamic-ontology#")

    TYPE_CLASS_MAP = {
        "Type-A": "NOTAM_TypeA",
        "Type-B": "NOTAM_TypeB",
        "Type-C": "NOTAM_TypeC",
        "Type-D": "NOTAM_TypeD",
        "Type-E": "NOTAM_TypeE",
        "Type-F": "NOTAM_TypeF",
        "Type-G": "NOTAM_TypeG",
    }

    def __init__(self, ontology_path: Union[str, Path]):
        self.ontology_path = Path(ontology_path)
        self.g = Graph()
        self.g.parse(str(self.ontology_path))
        self.g.bind("notam", self.NS)
        self._cache_class_and_property_names()


    def _cache_class_and_property_names(self) -> None:
        self.class_names = set()
        self.obj_prop_names = set()
        self.data_prop_names = set()

        for s in self.g.subjects(RDF.type, OWL.Class):
            if str(s).startswith(str(self.NS)):
                self.class_names.add(str(s).split("#")[-1])

        for s in self.g.subjects(RDF.type, OWL.ObjectProperty):
            if str(s).startswith(str(self.NS)):
                self.obj_prop_names.add(str(s).split("#")[-1])

        for s in self.g.subjects(RDF.type, OWL.DatatypeProperty):
            if str(s).startswith(str(self.NS)):
                self.data_prop_names.add(str(s).split("#")[-1])

    def has_class(self, name: str) -> bool:
        return name in self.class_names

    def has_obj_prop(self, name: str) -> bool:
        return name in self.obj_prop_names

    def has_data_prop(self, name: str) -> bool:
        return name in self.data_prop_names

    def uri(self, local_name: str):
        return self.NS[local_name]

    def _safe_id(self, value: Optional[str], prefix: str = "RES") -> str:
        if not value:
            return f"{prefix}_{uuid.uuid4().hex[:8]}"
        text = str(value).strip().replace("/", "_")
        text = re.sub(r"[^A-Za-z0-9_\-]+", "_", text)
        text = re.sub(r"_+", "_", text).strip("_")
        return text or f"{prefix}_{uuid.uuid4().hex[:8]}"

    def new_individual(self, class_name: str, identifier: Optional[str] = None):
        if not self.has_class(class_name):
            raise ValueError(f"本体中不存在类：{class_name}")
        local_name = self._safe_id(identifier, class_name)
        node = self.uri(local_name)
        self.g.add((node, RDF.type, self.uri(class_name)))
        return node

    def add_obj(self, s, p: str, o) -> None:
        if self.has_obj_prop(p):
            self.g.add((s, self.uri(p), o))

    def _is_empty_value(self, value: Any) -> bool:
        if value is None:
            return True
        if isinstance(value, str) and value.strip() == "":
            return True
        if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
            return True
        return False

    def _has_effective_content(self, data: Any) -> bool:
        if self._is_empty_value(data):
            return False
        if isinstance(data, dict):
            return any(self._has_effective_content(v) for v in data.values())
        if isinstance(data, (list, tuple, set)):
            return any(self._has_effective_content(v) for v in data)
        return True

    def _non_empty_items(self, data: JSONDict) -> JSONDict:
        if not isinstance(data, dict):
            return {}
        return {k: v for k, v in data.items() if self._has_effective_content(v)}

    def add_text(self, s, p: str, value: Any, datatype=None) -> None:
        if self._is_empty_value(value):
            return
        if isinstance(value, str):
            value = value.strip()
            if value == "":
                return
        if not self.has_data_prop(p):
            return
        if datatype is None:
            lit = Literal(value)
        else:
            lit = Literal(value, datatype=datatype)
        self.g.add((s, self.uri(p), lit))

    def add_name_identifier_text(self, node, name: Optional[str] = None,
                                 identifier: Optional[str] = None,
                                 text: Optional[str] = None) -> None:
        self.add_text(node, "hasName", name)
        self.add_text(node, "hasIdentifier", identifier)
        self.add_text(node, "hasText", text)

    def _ensure_notam_notice_type(self, notam_node) -> None:
        if self.has_class("NOTAMNotice"):
            self.g.add((notam_node, RDF.type, self.uri("NOTAMNotice")))


    def map_notam(
        self,
        raw_text: str,
        pred_label: str,
        structured_info: JSONDict,
        entities: JSONDict,
    ):
        if pred_label not in self.TYPE_CLASS_MAP:
            raise ValueError(f"不支持的类别：{pred_label}")

        notam_id = structured_info.get("id") or structured_info.get("identifier") or uuid.uuid4().hex[:8]
        notam_node = self.new_individual(self.TYPE_CLASS_MAP[pred_label], f"NOTAM_{self._safe_id(notam_id)}")
        self._ensure_notam_notice_type(notam_node)

        self.add_text(notam_node, "hasIdentifier", structured_info.get("id"))
        self.add_text(notam_node, "hasText", raw_text)
        self.add_text(notam_node, "hasDescriptionText", structured_info.get("E"))

        for key in ("start_time", "end_time", "daily_schedule"):
            self.add_text(notam_node, "hasDateTimeValue", structured_info.get(key))

        self._attach_time_constraint_if_needed(notam_node, structured_info)
        self._attach_altitude_constraints_if_needed(notam_node, structured_info)
        self._attach_general_reference_if_needed(notam_node, structured_info)

        if pred_label == "Type-A":
            self._map_type_a(notam_node, structured_info, entities)
        elif pred_label == "Type-B":
            self._map_type_b(notam_node, structured_info, entities)
        elif pred_label == "Type-C":
            self._map_type_c(notam_node, structured_info, entities)
        elif pred_label == "Type-D":
            self._map_type_d(notam_node, structured_info, entities)
        elif pred_label == "Type-E":
            self._map_type_e(notam_node, structured_info, entities)
        elif pred_label == "Type-F":
            self._map_type_f(notam_node, structured_info, entities)
        elif pred_label == "Type-G":
            self._map_type_g(notam_node, structured_info, entities)

        return notam_node

    def save(self, output_path: Union[str, Path], fmt: str = "xml") -> Path:
        output_path = Path(output_path)
        self.g.serialize(destination=str(output_path), format=fmt)
        return output_path


    def _attach_time_constraint_if_needed(self, notam_node, structured_info: JSONDict) -> None:
        daily_schedule = structured_info.get("daily_schedule")
        if self._has_effective_content(daily_schedule) and self.has_class("TimeConstraint"):
            tc = self.new_individual("TimeConstraint", f"TimeConstraint_{uuid.uuid4().hex[:8]}")
            self.add_text(tc, "hasTimeConstraintText", daily_schedule)
            self.add_obj(notam_node, "hasConstraint", tc)

    def _attach_altitude_constraints_if_needed(self, notam_node, structured_info: JSONDict) -> None:
        lower_limit = structured_info.get("lower_limit")
        upper_limit = structured_info.get("upper_limit")
        if self._has_effective_content(lower_limit) or self._has_effective_content(upper_limit):
            if self.has_class("AltitudeConstraint"):
                alt = self.new_individual("AltitudeConstraint", f"AltitudeConstraint_{uuid.uuid4().hex[:8]}")
                self.add_text(alt, "hasLowerAltitude", lower_limit)
                self.add_text(alt, "hasUpperAltitude", upper_limit)
                self.add_obj(notam_node, "hasConstraint", alt)

    def _attach_general_reference_if_needed(self, notam_node, structured_info: JSONDict) -> None:
        fir = structured_info.get("FIR")
        target = structured_info.get("target")
        operation = structured_info.get("operation")
        ref_parts = [p for p in [fir, target, operation] if p]
        if ref_parts and self.has_class("Reference"):
            ref = self.new_individual("Reference", f"Reference_{uuid.uuid4().hex[:8]}")
            self.add_text(ref, "hasText", " | ".join(ref_parts))
            self.add_obj(notam_node, "hasReference", ref)


    def _create_reason(self, event_node, text: Optional[str], class_name: str = "OperationalReason"):
        if not self._has_effective_content(text):
            return None
        if not self.has_class(class_name):
            return None
        reason = self.new_individual(class_name, f"{class_name}_{uuid.uuid4().hex[:8]}")
        self.add_text(reason, "hasText", text)
        self.add_obj(event_node, "hasReason", reason)
        return reason

    def _create_restriction(self, event_node, text: Optional[str], class_name: str = "Restriction"):
        if not self._has_effective_content(text):
            return None
        if not self.has_class(class_name):
            return None
        res = self.new_individual(class_name, f"{class_name}_{uuid.uuid4().hex[:8]}")
        self.add_text(res, "hasText", text)
        self.add_obj(event_node, "hasConstraint", res)
        return res

    def _create_reference_doc(self, holder_node, refs: Union[None, str, List[str]]):
        if not self.has_class("ReferenceDocument") or self._is_empty_value(refs):
            return None
        if isinstance(refs, str):
            refs = [refs]
        refs = [r.strip() for r in refs if isinstance(r, str) and r.strip()]
        if not refs:
            return None
        last = None
        for i, ref_text in enumerate(refs):
            last = self.new_individual("ReferenceDocument", f"ReferenceDocument_{uuid.uuid4().hex[:8]}_{i}")
            self.add_text(last, "hasText", ref_text)
            self.add_obj(holder_node, "hasReference", last)
        return last

    def _create_declared_distance(self, event_node, dd: JSONDict):
        if not self.has_class("DeclaredDistance") or not self._has_effective_content(dd):
            return None
        node = self.new_individual("DeclaredDistance", f"DeclaredDistance_{uuid.uuid4().hex[:8]}")
        self.add_text(node, "hasTORA", dd.get("TORA"))
        self.add_text(node, "hasTODA", dd.get("TODA"))
        self.add_text(node, "hasASDA", dd.get("ASDA"))
        self.add_text(node, "hasLDA", dd.get("LDA"))
        self.add_obj(event_node, "hasParameter", node)
        return node

    def _create_affected_segment(self, event_node, text: Optional[str]):
        if not self._has_effective_content(text) or not self.has_class("AffectedSegment"):
            return None
        node = self.new_individual("AffectedSegment", f"AffectedSegment_{uuid.uuid4().hex[:8]}")
        self.add_text(node, "hasText", text)
        self.add_obj(event_node, "hasParameter", node)
        return node


    def _map_type_a(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        runway = entities.get("runway")
        aerodrome = entities.get("aerodrome")

        if self._has_effective_content(runway):
            event = self.new_individual("RunwayStatusEvent", f"RunwayStatusEvent_{uuid.uuid4().hex[:8]}")
            runway_node = self.new_individual(
                "Runway",
                f"Runway_{self._safe_id(runway.get('runway_identifier') or structured_info.get('aerodrome'))}",
            )
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", runway_node)
            self.add_text(runway_node, "hasIdentifier", runway.get("runway_identifier"))
            self.add_text(event, "hasStatusText", runway.get("runway_status"))
            self._create_reason(event, runway.get("runway_reason"))
            self._create_declared_distance(event, runway.get("declared_distance") or {})
            self._create_affected_segment(event, runway.get("affected_segment"))
            self._create_restriction(event, runway.get("exception"), "RestrictionException")

            # 关联机场
            if structured_info.get("aerodrome") and self.has_class("Aerodrome"):
                ad = self.new_individual("Aerodrome", f"Aerodrome_{self._safe_id(structured_info.get('aerodrome'))}")
                self.add_text(ad, "hasIdentifier", structured_info.get("aerodrome"))
                self.add_obj(runway_node, "belongsTo", ad)

        elif self._has_effective_content(aerodrome):
            event = self.new_individual("AerodromeStatusEvent", f"AerodromeStatusEvent_{uuid.uuid4().hex[:8]}")
            ad = self.new_individual("Aerodrome", f"Aerodrome_{self._safe_id(structured_info.get('aerodrome'))}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", ad)
            self.add_text(ad, "hasIdentifier", structured_info.get("aerodrome"))
            self.add_text(event, "hasStatusText", aerodrome.get("aerodrome_status"))
            self._create_reason(event, aerodrome.get("aerodrome_reason"))
            self._create_restriction(event, aerodrome.get("exception"), "RestrictionException")


    def _map_type_b(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        for item in entities.get("taxiway", []) or []:
            event = self.new_individual("TaxiwayStatusEvent", f"TaxiwayStatusEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual("Taxiway", f"Taxiway_{self._safe_id(item.get('taxiway_identifier'))}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)
            self.add_text(obj, "hasIdentifier", item.get("taxiway_identifier"))
            self.add_text(event, "hasStatusText", item.get("taxiway_status"))
            self._create_reason(event, item.get("taxiway_reason"))
            self._create_affected_segment(event, item.get("affected_segment"))

        for item in entities.get("apron", []) or []:
            event = self.new_individual("ApronStatusEvent", f"ApronStatusEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual("Apron", f"Apron_{self._safe_id(item.get('apron_identifier'))}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)
            self.add_text(obj, "hasIdentifier", item.get("apron_identifier"))
            self.add_text(event, "hasStatusText", item.get("apron_status"))
            self._create_reason(event, item.get("apron_reason"))
            self._create_affected_segment(event, item.get("affected_segment"))

        for item in entities.get("ground_work", []) or []:
            event = self.new_individual("GroundWorkActivityEvent", f"GroundWorkActivityEvent_{uuid.uuid4().hex[:8]}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_text(event, "hasGroundWorkType", item.get("ground_work_type"))
            self.add_text(event, "hasGroundWorkPositionText", item.get("ground_work_position"))
            self.add_text(event, "hasGroundWorkExtentText", item.get("ground_work_extent"))
            self.add_text(event, "hasGroundEquipmentText", item.get("equipment_present"))
            self.add_text(event, "hasSafetyRemarkText", item.get("safety_remark"))

        for item in entities.get("parking", []) or []:
            event = self.new_individual("ParkingRestrictionEvent", f"ParkingRestrictionEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual("ParkingStand", f"ParkingStand_{self._safe_id(item.get('parking_stand_number'))}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)
            self.add_text(obj, "hasIdentifier", item.get("parking_stand_number"))
            self._create_restriction(event, item.get("parking_restriction"))
            self._create_restriction(event, item.get("exception"), "RestrictionException")
            self.add_text(event, "hasAllocationPolicyText", item.get("allocation_policy"))


    def _map_type_c(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        navaid = entities.get("navaid") or {}
        if not self._has_effective_content(navaid):
            return

        event = self.new_individual("NavaidStatusEvent", f"NavaidStatusEvent_{uuid.uuid4().hex[:8]}")
        obj = self.new_individual("Navaid", f"Navaid_{self._safe_id(navaid.get('navaid_identifier') or navaid.get('navaid_type'))}")
        self.add_obj(notam_node, "hasEvent", event)
        self.add_obj(event, "concernsObject", obj)

        self.add_text(obj, "hasIdentifier", navaid.get("navaid_identifier"))
        self.add_text(obj, "hasName", navaid.get("navaid_type"))
        self.add_text(event, "hasStatusText", navaid.get("navaid_status"))
        self.add_text(event, "hasDescriptionText", navaid.get("affected_area"))

        freq = navaid.get("navaid_frequency")
        if self._has_effective_content(freq) and self.has_class("Frequency"):
            fnode = self.new_individual("Frequency", f"Frequency_{uuid.uuid4().hex[:8]}")
            self.add_text(fnode, "hasFrequencyValue", freq)
            self.add_obj(event, "hasParameter", fnode)

        channel = navaid.get("navaid_channel")
        if self._has_effective_content(channel) and self.has_class("Channel"):
            cnode = self.new_individual("Channel", f"Channel_{uuid.uuid4().hex[:8]}")
            self.add_text(cnode, "hasChannelValue", channel)
            self.add_obj(event, "hasParameter", cnode)

        related_runway = navaid.get("related_runway")
        if self._has_effective_content(related_runway) and self.has_class("Runway"):
            runway = self.new_individual("Runway", f"Runway_{self._safe_id(related_runway)}")
            self.add_text(runway, "hasIdentifier", related_runway)
            self.add_obj(event, "hasReference", runway)


    def _map_type_d(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        event = None

        activity = entities.get("airspace_activity") or {}
        if self._has_effective_content(activity):
            event = self.new_individual("AirspaceActivityEvent", f"AirspaceActivityEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual(
                "AirspaceActivity",
                f"AirspaceActivity_{self._safe_id(activity.get('airspace_activity_identifier') or activity.get('airspace_activity_type'))}",
            )
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)

            self.add_text(obj, "hasIdentifier", activity.get("airspace_activity_identifier"))
            self.add_text(obj, "hasActivityType", activity.get("airspace_activity_type"))
            self.add_text(event, "hasStatusText", activity.get("airspace_activity_status"))
            self._create_reason(event, activity.get("airspace_activity_reason"))

        geo = entities.get("geographical_area") or {}
        if self._has_effective_content(geo) and self.has_class("SpatialArea"):
            area = self.new_individual("SpatialArea", f"SpatialArea_{uuid.uuid4().hex[:8]}")

            center = geo.get("center") or {}
            lat = center.get("latitude")
            lon = center.get("longitude")
            center_text = None
            if self._has_effective_content(lat) and self._has_effective_content(lon):
                center_text = f"{lat},{lon}"
            elif self._has_effective_content(lat):
                center_text = lat
            elif self._has_effective_content(lon):
                center_text = lon

            self.add_text(area, "hasDescriptionText", geo.get("boundary_points"))
            self.add_text(area, "hasCenterCoordinate", center_text)
            self.add_text(area, "hasNumericValue", geo.get("radius"))

            if event is not None:
                self.add_obj(event, "concernsObject", area)
            else:
                self.add_obj(notam_node, "hasReference", area)

        alt = entities.get("altitude_limit") or {}
        if self._has_effective_content(alt) and self.has_class("AltitudeConstraint"):
            node = self.new_individual("AltitudeConstraint", f"AltitudeConstraint_{uuid.uuid4().hex[:8]}")
            self.add_text(node, "hasLowerAltitude", alt.get("lower_limit"))
            self.add_text(node, "hasUpperAltitude", alt.get("upper_limit"))

            if event is not None:
                self.add_obj(event, "hasConstraint", node)
            else:
                self.add_obj(notam_node, "hasConstraint", node)

        time_activity = entities.get("time_activity") or {}
        if self._has_effective_content(time_activity) and self.has_class("TimeConstraint"):
            tnode = self.new_individual("TimeConstraint", f"TimeConstraint_{uuid.uuid4().hex[:8]}")
            self.add_text(tnode, "hasTimePeriodText", time_activity.get("period"))
            self.add_text(tnode, "hasDateText", time_activity.get("dates"))

            if event is not None:
                self.add_obj(event, "hasConstraint", tnode)
            else:
                self.add_obj(notam_node, "hasConstraint", tnode)

        route_impact = entities.get("route_impact") or {}
        if isinstance(route_impact, dict) and self._has_effective_content(route_impact) and self.has_class(
                "RouteImpact"):
            for field_key in ["affected_route", "alternate_route", "altitude_restriction"]:
                value = route_impact.get(field_key)
                if self._has_effective_content(value):
                    node = self.new_individual("RouteImpact", f"RouteImpact_{uuid.uuid4().hex[:8]}")
                    self.add_text(node, "hasText", value)

                    if event is not None:
                        self.add_obj(event, "hasParameter", node)
                    else:
                        self.add_obj(notam_node, "hasReference", node)

        self._create_reference_doc(notam_node, entities.get("reference"))


    def _map_type_e(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        event = None

        procedure = entities.get("procedure") or {}
        if self._has_effective_content(procedure):
            event = self.new_individual("ProcedureStatusEvent", f"ProcedureStatusEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual(
                "Procedure",
                f"Procedure_{self._safe_id(procedure.get('procedure_name') or procedure.get('procedure_type'))}",
            )
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)

            self.add_text(obj, "hasName", procedure.get("procedure_name"))
            self.add_text(obj, "hasProcedureType", procedure.get("procedure_type"))
            self.add_text(obj, "hasIdentifier", procedure.get("procedure_name"))
            self.add_text(event, "hasStatusText", procedure.get("procedure_status"))

            if self._has_effective_content(procedure.get("related_runway")):
                self._create_restriction(event, procedure.get("related_runway"))

            if self._has_effective_content(procedure.get("procedure_amendment")):
                self._create_reason(event, procedure.get("procedure_amendment"))

            transitions = procedure.get("procedure_transition") or []
            if isinstance(transitions, list) and self.has_class("ProcedureTransition"):
                for tr_text in transitions:
                    if self._has_effective_content(tr_text):
                        tr = self.new_individual("ProcedureTransition", f"ProcedureTransition_{uuid.uuid4().hex[:8]}")
                        self.add_text(tr, "hasText", tr_text)
                        self.add_obj(event, "hasParameter", tr)

        minimums = entities.get("minimums") or {}
        if self._has_effective_content(minimums) and self.has_class("ProcedureConstraint"):
            node = self.new_individual("ProcedureConstraint", f"ProcedureConstraint_{uuid.uuid4().hex[:8]}")

            min_parts = []
            for key in ["minimums_DA", "minimums_MDA", "minimums_HAT_HAA", "minimums_visibility"]:
                value = minimums.get(key)
                if self._has_effective_content(value):
                    min_parts.append(f"{key}: {value}")

            categories = minimums.get("minimums_categories") or []
            if isinstance(categories, list) and categories:
                cats = [str(x).strip() for x in categories if self._has_effective_content(x)]
                if cats:
                    min_parts.append(f"minimums_categories: {', '.join(cats)}")

            if min_parts:
                self.add_text(node, "hasMinimumsText", " | ".join(min_parts))
                self.add_obj(notam_node, "hasConstraint", node)

        obstacles = entities.get("obstacle") or []
        if isinstance(obstacles, list):
            for obs in obstacles:
                if not isinstance(obs, dict) or not self._has_effective_content(obs):
                    continue
                parts = []
                for key in [
                    "obstacle_description",
                    "obstacle_distance_from_DER",
                    "obstacle_lateral_offset",
                    "obstacle_height_AGL",
                    "obstacle_height_MSL",
                    "obstacle_reference",
                ]:
                    value = obs.get(key)
                    if self._has_effective_content(value):
                        parts.append(f"{key}: {value}")
                if parts:
                    self._create_restriction(notam_node, " | ".join(parts))

        navaid_impact = entities.get("navaid_impact") or {}
        if self._has_effective_content(navaid_impact):
            txt_parts = [
                navaid_impact.get("navaid_name"),
                navaid_impact.get("navaid_reason"),
            ]
            affected_proc = navaid_impact.get("affected_procedure") or []
            if isinstance(affected_proc, list):
                ap = [str(x).strip() for x in affected_proc if self._has_effective_content(x)]
                if ap:
                    txt_parts.append(", ".join(ap))

            txt = " | ".join([str(x) for x in txt_parts if self._has_effective_content(x)])
            if txt:
                self._create_restriction(notam_node, txt)
                self.add_text(notam_node, "hasNavaidImpactText", txt)

        equipment_requirement = entities.get("equipment_requirement") or {}
        if self._has_effective_content(equipment_requirement):
            self.add_text(
                notam_node,
                "hasEquipmentRequirementText",
                equipment_requirement.get("equipment_requirement")
            )
            self._create_restriction(
                notam_node,
                equipment_requirement.get("exception"),
                "RestrictionException"
            )

        climb = entities.get("climb_performance") or {}
        if self._has_effective_content(climb) and self.has_class("Parameter"):
            node = self.new_individual("Parameter", f"Parameter_{uuid.uuid4().hex[:8]}")
            self.add_text(node, "hasClimbGradient", climb.get("climb_rate"))
            self.add_text(node, "hasClimbAltitude", climb.get("climb_until_altitude"))
            self.add_obj(notam_node, "hasParameter", node)

        self._create_reference_doc(notam_node, entities.get("reference"))


    def _map_type_f(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        for item in entities.get("runway_conditions", []) or []:
            if not self._has_effective_content(item):
                continue
            event = self.new_individual("RunwayObservationEvent", f"RunwayObservationEvent_{uuid.uuid4().hex[:8]}")
            obj = self.new_individual("Runway", f"Runway_{self._safe_id(item.get('runway_identifier'))}")
            self.add_obj(notam_node, "hasEvent", event)
            self.add_obj(event, "concernsObject", obj)

            self.add_text(obj, "hasIdentifier", item.get("runway_identifier"))
            self.add_text(event, "hasSurfaceConditionCode", item.get("runway_friction_code"))
            self.add_text(event, "hasContaminationText", item.get("coverage_percentage"))
            self.add_text(event, "hasNumericValue", item.get("surface_depth"))
            self.add_text(event, "hasText", item.get("surface_type"))
            self.add_text(event, "hasStatusText", item.get("surface_condition"))
            self.add_text(event, "hasDescriptionText", item.get("width_affected"))
            self.add_text(event, "hasSafetyRemarkText", item.get("remainder_condition"))
            self.add_text(event, "hasDeicingText", item.get("deicing_treatment"))
            self.add_text(event, "hasObservationTime", item.get("observation_time"))
            self.add_text(event, "hasWeatherText", item.get("temperature"))

        weather = entities.get("aerodrome_weather") or {}
        if self._has_effective_content(weather) and self.has_class("WeatherObservationEvent"):
            event = self.new_individual("WeatherObservationEvent", f"WeatherObservationEvent_{uuid.uuid4().hex[:8]}")
            self.add_obj(notam_node, "hasEvent", event)
            summary = " | ".join([
                f"VIS:{weather.get('visibility')}" if weather.get("visibility") else "",
                f"PRECIP:{weather.get('precipitation')}" if weather.get("precipitation") else "",
                f"TEMP:{weather.get('temperature')}" if weather.get("temperature") else "",
            ]).strip(" |")
            self.add_text(event, "hasWeatherText", summary or None)
            self.add_text(event, "hasBrakingActionText", weather.get("braking_action"))
            self.add_text(event, "hasSafetyRemarkText", weather.get("remarks"))


    def _map_type_g(self, notam_node, structured_info: JSONDict, entities: JSONDict) -> None:
        if not self._has_effective_content(entities):
            return
        event = self.new_individual("FacilityServiceEvent", f"FacilityServiceEvent_{uuid.uuid4().hex[:8]}")
        obj = self.new_individual("Facility", f"Facility_{self._safe_id(entities.get('facility_name'))}")
        self.add_obj(notam_node, "hasEvent", event)
        self.add_obj(event, "concernsObject", obj)

        self.add_text(obj, "hasName", entities.get("facility_name"))
        self.add_text(event, "hasStatusText", entities.get("facility_status"))
        self.add_text(event, "hasDescriptionText", entities.get("service_type"))
        self.add_text(event, "hasTimeConstraintText", entities.get("operating_hours") or entities.get("time_schedule"))

        if self._has_effective_content(entities.get("location_description")) and self.has_class("LocationDescription"):
            loc = self.new_individual("LocationDescription", f"LocationDescription_{uuid.uuid4().hex[:8]}")
            self.add_text(loc, "hasText", entities.get("location_description"))
            self.add_obj(event, "hasParameter", loc)

        if self._has_effective_content(entities.get("contact_info")) and self.has_class("ContactInfo"):
            cnode = self.new_individual("ContactInfo", f"ContactInfo_{uuid.uuid4().hex[:8]}")
            self.add_text(cnode, "hasText", entities.get("contact_info"))
            self.add_obj(event, "hasParameter", cnode)

        if self._has_effective_content(entities.get("altitude_range")) and self.has_class("AltitudeConstraint"):
            alt = self.new_individual("AltitudeConstraint", f"AltitudeConstraint_{uuid.uuid4().hex[:8]}")
            self.add_text(alt, "hasText", entities.get("altitude_range"))
            self.add_obj(event, "hasConstraint", alt)

        self._create_reference_doc(event, entities.get("reference_doc"))
        self._create_restriction(event, entities.get("operational_impact"))
        self._create_reason(event, entities.get("event_type"), "Reason")

    def validate_dynamic_activation(self, notam_node) -> List[str]:
        """返回错误列表；空列表表示通过。"""
        errors: List[str] = []
        type_names = {
            str(o).split("#")[-1]
            for o in self.g.objects(notam_node, RDF.type)
            if str(o).startswith(str(self.NS)) and str(o).split("#")[-1].startswith("NOTAM_Type")
        }

        if len(type_names) != 1:
            errors.append(f"NOTAM 实例必须且只能属于一个类型子本体，当前：{sorted(type_names)}")

        events = list(self.g.objects(notam_node, self.uri("hasEvent"))) if self.has_obj_prop("hasEvent") else []
        if not events:
            errors.append("NOTAM 实例未关联任何 OperationalEvent。")

        for event in events:
            concern_targets = list(self.g.objects(event, self.uri("concernsObject"))) if self.has_obj_prop("concernsObject") else []
            event_type_names = {
                str(o).split("#")[-1]
                for o in self.g.objects(event, RDF.type)
                if str(o).startswith(str(self.NS))
            }
            if any(x in event_type_names for x in [
                "RunwayStatusEvent", "RunwayObservationEvent", "AerodromeStatusEvent",
                "TaxiwayStatusEvent", "ApronStatusEvent", "ParkingRestrictionEvent",
                "NavaidStatusEvent", "ProcedureStatusEvent", "FacilityServiceEvent",
                "AirspaceActivityEvent",
            ]) and not concern_targets:
                errors.append(f"事件 {event} 缺少 concernsObject。")

        return errors


def map_single_notam_to_rdf(
    ontology_path: Union[str, Path],
    raw_text: str,
    pred_label: str,
    structured_info: JSONDict,
    entities: JSONDict,
    output_path: Optional[Union[str, Path]] = None,
    output_format: str = "xml",
) -> Tuple[DynamicNOTAMRDFMapper, Any, List[str]]:
    mapper = DynamicNOTAMRDFMapper(ontology_path)
    notam_node = mapper.map_notam(raw_text, pred_label, structured_info, entities)
    errors = mapper.validate_dynamic_activation(notam_node)
    if output_path:
        mapper.save(output_path, fmt=output_format)
    return mapper, notam_node, errors


if __name__ == "__main__":
    sample_raw = """(A0910/24 NOTAMN\nQ) LYBA/QMRLC/IV/NBO/A /000/999/4449N02018E005\nA) LYBE B) 2402272320 C) 2402280445\nE) RWY 12R/30L CLSD EXC FOR EMERG LDG DUE TO WIP.)"""

    sample_structured = {
        "id": "A0910/24",
        "operation": "NOTAMN",
        "target": "QMRLC",
        "FIR": "LYBA",
        "aerodrome": "LYBE",
        "start_time": "2402272320",
        "end_time": "2402280445",
        "daily_schedule": None,
        "lower_limit": "000",
        "upper_limit": "999",
        "E": "RWY 12R/30L CLSD EXC FOR EMERG LDG DUE TO WIP.",
    }

    sample_entities = {
        "runway": {
            "runway_identifier": "12R/30L",
            "runway_status": "CLSD",
            "runway_reason": "WIP",
            "declared_distance": {
                "TORA": None,
                "TODA": None,
                "ASDA": None,
                "LDA": None,
            },
            "affected_segment": None,
            "exception": "EMERG LDG",
        }
    }

    mapper, notam_node, validation_errors = map_single_notam_to_rdf(
        ontology_path="hxtg.rdf",
        raw_text=sample_raw,
        pred_label="Type-A",
        structured_info=sample_structured,
        entities=sample_entities,
        output_path="mapped_notam.rdf",
        output_format="xml",
    )

    print(f"映射完成：{notam_node}")
    if validation_errors:
        print("发现问题：")
        for err in validation_errors:
            print("-", err)
    else:
        print("动态激活校验通过。")
