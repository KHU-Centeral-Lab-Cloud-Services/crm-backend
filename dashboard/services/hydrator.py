from copy import deepcopy


def hydrate_schema(schema, data):
    schema = deepcopy(schema)

    for field in schema:
        field["value"] = data.get(field["id"])

    return schema