import os
import re

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

BACKEND_ROUTES = set()
FRONTEND_CALLS = []

# ---------- BACKEND ----------
def scan_backend_routes():
    api_path = os.path.join(PROJECT_ROOT, "backend/app/api")
    route_pattern = re.compile(r'@router\.(get|post|put|patch|delete)\("([^"]+)"')

    for root, _, files in os.walk(api_path):
        for file in files:
            if file.endswith(".py"):
                with open(os.path.join(root, file), encoding="utf-8") as f:
                    for line in f:
                        match = route_pattern.search(line)
                        if match:
                            BACKEND_ROUTES.add(match.group(2))


# ---------- FRONTEND ----------
def scan_frontend_calls():
    client_pattern = re.compile(r'client\.(get|post|put|patch|delete)\(\s*[\'"]([^\'"]+)')
    limit_pattern = re.compile(r'limit\s*[:=]\s*(\d+)')
    get_usage_pattern = re.compile(r'\.get\(')

    for folder in ["dashboard", "mobile"]:
        base = os.path.join(PROJECT_ROOT, folder)
        for root, _, files in os.walk(base):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    with open(path, encoding="utf-8") as f:
                        content = f.read()

                        for call in client_pattern.finditer(content):
                            FRONTEND_CALLS.append({
                                "file": path.replace(PROJECT_ROOT, ""),
                                "method": call.group(1),
                                "endpoint": call.group(2),
                                "limit": find_limit(content),
                                "uses_get": bool(get_usage_pattern.search(content))
                            })


def find_limit(content):
    match = re.search(r'limit\s*[:=]\s*(\d+)', content)
    return int(match.group(1)) if match else None


# ---------- ANALYSE ----------
def analyse():
    print("\n🔍 API CONSISTENCY REPORT\n")

    backend_set = set(BACKEND_ROUTES)

    for call in FRONTEND_CALLS:
        endpoint = call["endpoint"]

        if endpoint not in backend_set:
            print(f"❌ Endpoint inexistant : {endpoint}")
            print(f"   ↳ {call['file']}")

        if call["limit"] and call["limit"] > 100:
            print(f"⚠️ limit trop élevé ({call['limit']}) : {endpoint}")
            print(f"   ↳ {call['file']}")

        if call["uses_get"]:
            print(f"⚠️ .get() utilisé (possible LISTE) : {endpoint}")
            print(f"   ↳ {call['file']}")

    unused = backend_set - {c["endpoint"] for c in FRONTEND_CALLS}
    for endpoint in unused:
        print(f"⚠️ Endpoint backend jamais utilisé : {endpoint}")


if __name__ == "__main__":
    scan_backend_routes()
    scan_frontend_calls()
    analyse()
