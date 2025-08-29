from flask import Flask, render_template, request, jsonify
import json
import copy
from pathlib import Path

app = Flask(__name__)

# ---------- Defaults ----------
DEFAULT_OBJECT_SETTINGS = [
    {'label': 'MultiMaksIndex', 'type': 'number', 'value': 0, 'min': 0, 'max': 255, 'step': 1},

    {'label': 'Use Grunge', 'type': 'checkbox', 'value': True},
    {'label': 'Grunge Invert', 'type': 'checkbox', 'value': False},
    # Range(0, 1)
    {'label': 'Grunge Offset', 'type': 'range', 'value': 0.361, 'min': 0, 'max': 1, 'step': 0.001},
    # Range(1, 20)
    {'label': 'Grunge Contrast', 'type': 'range', 'value': 3, 'min': 1, 'max': 20, 'step': 0.1},

    {'label': 'Use Triplanar', 'type': 'checkbox', 'value': True},
    {'label': 'Triplanar Invert', 'type': 'checkbox', 'value': False},
    # Range(0.02, 0.5) -> expand to 0..1
    {'label': 'Triplanar Tile', 'type': 'range', 'value': 0.07, 'min': 0, 'max': 1, 'step': 0.001},
    # Range(0, 1)
    {'label': 'Triplanar Offset', 'type': 'range', 'value': 0.391, 'min': 0, 'max': 1, 'step': 0.001},
    # Range(1, 20)
    {'label': 'Triplanar Contrast', 'type': 'range', 'value': 10.7, 'min': 1, 'max': 20, 'step': 0.1},

    {'label': 'Limit Masks with Height', 'type': 'checkbox', 'value': False},
    {'label': 'Height Invert', 'type': 'checkbox', 'value': False},
    # Range(-1, 1)
    {'label': 'Height Offset', 'type': 'range', 'value': -0.43, 'min': -1, 'max': 1, 'step': 0.01},
    # Range(1, 20)
    {'label': 'Height Contrast', 'type': 'range', 'value': 1, 'min': 1, 'max': 20, 'step': 0.1},

    {'label': 'Use Triplanar 2', 'type': 'checkbox', 'value': False},
    {'label': 'Triplanar 2 Invert', 'type': 'checkbox', 'value': False},
    # Range(0.01, 0.5) -> expand to 0..1
    {'label': 'Triplanar 2 Tile', 'type': 'range', 'value': 0.143, 'min': 0, 'max': 1, 'step': 0.001},
    # Range(0, 1)
    {'label': 'Triplanar 2 Offset', 'type': 'range', 'value': 0.03, 'min': 0, 'max': 1, 'step': 0.001},
    # Range(1, 20)
    {'label': 'Triplanar 2 Contrast', 'type': 'range', 'value': 1, 'min': 1, 'max': 20, 'step': 0.1},

    {'label': 'Use VertexPaint', 'type': 'checkbox', 'value': False},
    # Range(0, 0.95) -> expand to 0..1
    {'label': 'VP Width', 'type': 'range', 'value': 0.3, 'min': 0, 'max': 1, 'step': 0.01},
    # Range(1, 5)
    {'label': 'VP Contrast', 'type': 'range', 'value': 1.63, 'min': 1, 'max': 5, 'step': 0.01},
    # Range(0.01, 1) -> expand min to 0..1
    {'label': 'VP Mask Tile', 'type': 'range', 'value': 0.1, 'min': 0, 'max': 1, 'step': 0.01},
    # Range(0, 1)
    {'label': 'VP Mask Offset', 'type': 'range', 'value': 0.5, 'min': 0, 'max': 1, 'step': 0.01},
    # Range(1, 20)
    {'label': 'VP Mask Contrast', 'type': 'range', 'value': 1, 'min': 1, 'max': 20, 'step': 0.1},

    {'label': 'Use Dirt', 'type': 'checkbox', 'value': True},
    {'label': 'Dirt Color', 'type': 'color', 'value': '#000000'},
    {'label': 'Invert Dirt Height', 'type': 'checkbox', 'value': False},
    # Range(0.01, 0.5) -> expand to 0..1
    {'label': 'Dirt Tile', 'type': 'range', 'value': 0.01, 'min': 0, 'max': 1, 'step': 0.01},
    # Range(-1, 1)
    {'label': 'Dirt Offset', 'type': 'range', 'value': 0.14, 'min': -1, 'max': 1, 'step': 0.01},
    # Range(1, 10)
    {'label': 'Dirt Contrast', 'type': 'range', 'value': 2.42, 'min': 1, 'max': 10, 'step': 0.01},

    {'label': 'Limit Dirt with Height', 'type': 'checkbox', 'value': True},
    {'label': 'Dirt Height Invert', 'type': 'checkbox', 'value': False},
    # Range(-1, 1)
    {'label': 'Dirt Height Offset', 'type': 'range', 'value': 0, 'min': -1, 'max': 1, 'step': 0.01},
    # Range(1, 20)
    {'label': 'Dirt Height Contrast', 'type': 'range', 'value': 1, 'min': 1, 'max': 20, 'step': 0.1},
]

def default_initial_objects():
    # Deep-copy defaults so each object has its own setting instances
    return [
        {"id": "obj-1678886401", "name": "Floor", "settings": copy.deepcopy(DEFAULT_OBJECT_SETTINGS)},
        {"id": "obj-1678886402", "name": "Walls", "settings": copy.deepcopy(DEFAULT_OBJECT_SETTINGS)},
    ]

# Where we persist the JSON (Flask instance folder)
DATA_DIR = Path(app.instance_path)
DATA_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = DATA_DIR / "objects_state.json"

def load_state_file():
    if STATE_FILE.exists():
        try:
            with STATE_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            app.logger.warning("Failed to read state file: %s", e)
    return None

def save_state_file(state):
    try:
        with STATE_FILE.open("w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        app.logger.exception("Failed to write state file")
        return False

# ---------- Pages ----------
@app.route("/")
def index():
    # We still send defaults to the template (used as fallback and for "Reset All")
    initial_objects = default_initial_objects()
    return render_template(
        "index.html",
        initial_objects_json=json.dumps(initial_objects),
        default_settings_json=json.dumps(DEFAULT_OBJECT_SETTINGS),
    )

# ---------- API for persistence ----------
@app.get("/api/state")
def api_get_state():
    saved = load_state_file()
    if saved is None:
        saved = default_initial_objects()
    return jsonify(saved)

@app.post("/api/state")
def api_post_state():
    try:
        state = request.get_json(force=True)
        if not isinstance(state, list):
            return jsonify({"ok": False, "error": "State must be a list"}), 400
        if not save_state_file(state):
            return jsonify({"ok": False, "error": "Failed to save"}), 500
        return jsonify({"ok": True})
    except Exception as e:
        app.logger.exception("Invalid payload")
        return jsonify({"ok": False, "error": str(e)}), 400

@app.post("/api/reset")
def api_reset_state():
    state = default_initial_objects()
    save_state_file(state)
    return jsonify({"ok": True, "state": state})

if __name__ == "__main__":
    app.run(debug=True)