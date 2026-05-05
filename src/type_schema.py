# JSON Schema (draft-2020-12 compatible) - cleaned & standardized

TypeA_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "oneOf": [
        {
            "type": "object",
            "properties": {
                "runway": {
                    "type": "object",
                    "properties": {
                        "runway_identifier": {"type": ["string", "null"]},  # runway number without "RWY"
                        "runway_status": {
                            "type": ["string", "null"],
                            "enum": ["CLSD", "DLIMITE", "PARTIALLY CLSD", "OPEN", None]
                        },
                        "runway_reason": {"type": ["string", "null"]},
                        "declared_distance": {
                            "type": "object",
                            "properties": {
                                "TORA": {"type": ["string", "null"]},
                                "TODA": {"type": ["string", "null"]},
                                "ASDA": {"type": ["string", "null"]},
                                "LDA": {"type": ["string", "null"]}
                            },
                            "required": ["TORA", "TODA", "ASDA", "LDA"],
                            "additionalProperties": False
                        },
                        "affected_segment": {"type": ["string", "null"]},
                        "exception": {"type": ["string", "null"]}
                    },
                    "required": ["runway_identifier", "runway_status"],
                    "additionalProperties": False
                }
            },
            "required": ["runway"],
            "additionalProperties": False
        },
        {
            "type": "object",
            "properties": {
                "aerodrome": {
                    "type": "object",
                    "properties": {
                        "aerodrome_status": {
                            "type": ["string", "null"],
                            "enum": [
                                "CLSD", "LIMITED",
                                "NOT AVBL AS ALTERNATE AERODROME",
                                "OPEN", None
                            ]
                        },
                        "aerodrome_reason": {"type": ["string", "null"]},
                        "exception": {"type": ["string", "null"]}
                    },
                    "additionalProperties": False
                }
            },
            "required": ["aerodrome"],
            "additionalProperties": False
        }
    ],
    "additionalProperties": False
}

TypeB_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "oneOf": [
        {
            "type": "object",
            "properties": {
                "taxiway": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "taxiway_identifier": {"type": ["string", "null"]},
                            "taxiway_status": {"type": ["string", "null"]},
                            "taxiway_reason": {"type": ["string", "null"]},
                            "affected_segment": {"type": ["string", "null"]}
                        },
                        "additionalProperties": False
                    }
                }
            },
            "required": ["taxiway"],
            "additionalProperties": False
        },
        {
            "type": "object",
            "properties": {
                "apron": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "apron_identifier": {"type": ["string", "null"]},
                            "apron_status": {"type": ["string", "null"]},
                            "apron_reason": {"type": ["string", "null"]},
                            "affected_segment": {"type": ["string", "null"]}
                        },
                        "additionalProperties": False
                    }
                }
            },
            "required": ["apron"],
            "additionalProperties": False
        },
        {
            "type": "object",
            "properties": {
                "ground_work": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "ground_work_type": {"type": ["string", "null"]},
                            "equipment_present": {"type": ["string", "null"]},
                            "ground_work_position": {"type": ["string", "null"]},
                            "ground_work_extent": {"type": ["string", "null"]},
                            "safety_remark": {"type": ["string", "null"]}
                        },
                        "additionalProperties": False
                    }
                }
            },
            "required": ["ground_work"],
            "additionalProperties": False
        },
        {
            "type": "object",
            "properties": {
                "parking": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "parking_stand_number": {"type": ["string", "null"]},
                            "parking_restriction": {"type": ["string", "null"]},
                            "exception": {"type": ["string", "null"]},
                            "allocation_policy": {"type": ["string", "null"]}
                        },
                        "additionalProperties": False
                    }
                }
            },
            "required": ["parking"],
            "additionalProperties": False
        }
    ],
    "additionalProperties": False
}

TypeC_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "navaid": {
            "type": "object",
            "properties": {
                "navaid_type": {"type": ["string", "null"]},
                "navaid_identifier": {"type": ["string", "null"]},
                "related_runway": {"type": ["string", "null"]},
                "navaid_frequency": {"type": ["string", "null"]},
                "navaid_channel": {"type": ["string", "null"]},
                "navaid_status": {"type": ["string", "null"]},
                "affected_area": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        }
    },
    "required": ["navaid"],
    "additionalProperties": False
}

TypeD_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "airspace_activity": {
            "type": "object",
            "properties": {
                "airspace_activity_type": {"type": ["string", "null"]},
                "airspace_activity_identifier": {"type": ["string", "null"]},
                "airspace_activity_status": {"type": ["string", "null"]},
                "airspace_activity_reason": {"type": ["string", "null"]}
            },
            # FIX: your original required keys were ["type","status"] but field names differ
            "required": ["airspace_activity_type", "airspace_activity_status"],
            "additionalProperties": False
        },
        "geographical_area": {
            "type": "object",
            "properties": {
                "center": {
                    "type": "object",
                    "properties": {
                        "latitude": {"type": ["string", "null"]},
                        "longitude": {"type": ["string", "null"]}
                    },
                    "additionalProperties": False
                },
                "radius": {"type": ["string", "null"]},
                "boundary_points": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "reference": {"type": ["string", "null"]},
        "altitude_limit": {
            "type": "object",
            "properties": {
                "lower_limit": {"type": ["string", "null"]},
                "upper_limit": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "time_activity": {
            "type": "object",
            "properties": {
                "period": {"type": ["string", "null"]},
                "dates": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "route_impact": {
            "type": "object",
            "properties": {
                "affected_route": {"type": ["string", "null"]},
                "alternate_route": {"type": ["string", "null"]},
                "altitude_restriction": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        }
    },
    "required": ["airspace_activity"],
    "additionalProperties": False
}

TypeE_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "procedure": {
            "type": "object",
            "properties": {
                "procedure_type": {"type": ["string", "null"]},
                "procedure_name": {"type": ["string", "null"]},
                "related_runway": {"type": ["string", "null"]},
                "procedure_transition": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "procedure_amendment": {"type": ["string", "null"]},
                "procedure_status": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "minimums": {
            "type": "object",
            "properties": {
                "minimums_DA": {"type": ["string", "null"]},
                "minimums_MDA": {"type": ["string", "null"]},
                "minimums_HAT_HAA": {"type": ["string", "null"]},
                "minimums_visibility": {"type": ["string", "null"]},
                "minimums_categories": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "additionalProperties": False
        },
        "obstacle": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "obstacle_description": {"type": ["string", "null"]},
                    "obstacle_distance_from_DER": {"type": ["string", "null"]},
                    "obstacle_lateral_offset": {"type": ["string", "null"]},
                    "obstacle_height_AGL": {"type": ["string", "null"]},
                    "obstacle_height_MSL": {"type": ["string", "null"]},
                    "obstacle_reference": {"type": ["string", "null"]}
                },
                "additionalProperties": False
            }
        },
        "navaid_impact": {
            "type": "object",
            "properties": {
                "navaid_name": {"type": ["string", "null"]},
                "navaid_reason": {"type": ["string", "null"]},
                "affected_procedure": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "additionalProperties": False
        },
        "equipment_requirement": {
            "type": "object",
            "properties": {
                "equipment_requirement": {"type": ["string", "null"]},
                "exception": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "climb_performance": {
            "type": "object",
            "properties": {
                "climb_rate": {"type": ["string", "null"]},
                "climb_until_altitude": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        },
        "reference": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    # keep flexible: Type-E can be triggered by any of these components
    "additionalProperties": False
}

TypeF_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "runway_conditions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "runway_identifier": {"type": ["string", "null"]},
                    "runway_friction_code": {"type": ["string", "null"]},
                    "coverage_percentage": {"type": ["string", "null"]},
                    "surface_depth": {"type": ["string", "null"]},
                    "surface_type": {"type": ["string", "null"]},
                    "surface_condition": {"type": ["string", "null"]},
                    "width_affected": {"type": ["string", "null"]},
                    "remainder_condition": {"type": ["string", "null"]},
                    "deicing_treatment": {"type": ["string", "null"]},
                    "observation_time": {"type": ["string", "null"]},
                    "temperature": {"type": ["string", "null"]}
                },
                "additionalProperties": False
            }
        },
        "aerodrome_weather": {
            "type": "object",
            "properties": {
                "visibility": {"type": ["string", "null"]},
                "precipitation": {"type": ["string", "null"]},
                "temperature": {"type": ["string", "null"]},
                "braking_action": {"type": ["string", "null"]},
                "remarks": {"type": ["string", "null"]}
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}

TypeG_Schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "facility_name": {"type": "string"},
        "facility_status": {"type": "string"},
        "service_type": {"type": ["string", "null"]},
        "operating_hours": {"type": ["string", "null"]},
        "location_description": {"type": ["string", "null"]},
        "altitude_range": {"type": ["string", "null"]},
        "time_schedule": {"type": ["string", "null"]},
        "contact_info": {"type": ["string", "null"]},
        "reference_doc": {"type": ["string", "null"]},
        "event_type": {"type": ["string", "null"]},
        "operational_impact": {"type": ["string", "null"]}
    },
    "required": ["facility_name", "facility_status"],
    "additionalProperties": False
}

Type_Schema = {
    "Type-A": TypeA_Schema,
    "Type-B": TypeB_Schema,
    "Type-C": TypeC_Schema,
    "Type-D": TypeD_Schema,
    "Type-E": TypeE_Schema,
    "Type-F": TypeF_Schema,
    "Type-G": TypeG_Schema
}
