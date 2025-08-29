#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;
using System.IO;
using System.Collections.Generic;
using System;
using System.Globalization;

public static class MaterialJsonExporter
{
    // Export only the properties your web UI uses (display names must match)
    static readonly HashSet<string> UiLabels = new HashSet<string>
    {
        "Use Grunge",
        "Grunge Invert",
        "Grunge Offset",
        "Grunge Contrast",

        "Use Triplanar",
        "Triplanar Invert",
        "Triplanar Tile",
        "Triplanar Offset",
        "Triplanar Contrast",

        "Limit Masks with Height",
        "Height Invert",
        "Height Offset",
        "Height Contrast",

        "Use Triplanar 2",
        "Triplanar 2 Invert",
        "Triplanar 2 Tile",
        "Triplanar 2 Offset",
        "Triplanar 2 Contrast",

        "Use VertexPaint",
        "VP Width",
        "VP Contrast",
        "VP Mask Tile",
        "VP Mask Offset",
        "VP Mask Contrast",

        "Use Dirt",
        "Dirt Color",
        "Invert Dirt Height",
        "Dirt Tile",
        "Dirt Offset",
        "Dirt Contrast",
        "Limit Dirt with Height",
        "Dirt Height Invert",
        "Dirt Height Offset",
        "Dirt Height Contrast",
    };

    [MenuItem("Tools/Export Selected Material To JSON")]
    public static void ExportSelectedMaterialToJson()
    {
        var mat = Selection.activeObject as Material;
        if (mat == null)
        {
            EditorUtility.DisplayDialog("Export Material", "Select a Material in the Project first.", "OK");
            return;
        }

        var props = new SerializableDict<string, object>();
        var shader = mat.shader;

        // Iterate Shader Graph properties by index
        int count = ShaderUtil.GetPropertyCount(shader);
        for (int i = 0; i < count; i++)
        {
            var displayName = ShaderUtil.GetPropertyDescription(shader, i); // e.g., "Use Grunge"
            var propName = ShaderUtil.GetPropertyName(shader, i);       // e.g., "Boolean_DC2AF350"
            var propType = ShaderUtil.GetPropertyType(shader, i);       // Float, Range, Color, TexEnv, Vector

            // Only export the ones your web UI uses (by display name)
            if (!UiLabels.Contains(displayName))
                continue;

            switch (propType)
            {
                case ShaderUtil.ShaderPropertyType.Color:
                    {
                        Color c = mat.GetColor(propName);
                        props[displayName] = "#" + ColorUtility.ToHtmlStringRGB(c); // "#RRGGBB"
                        break;
                    }
                case ShaderUtil.ShaderPropertyType.Float:
                case ShaderUtil.ShaderPropertyType.Range:
                    {
                        float f = mat.GetFloat(propName);
                        props[displayName] = f; // toggles are 0/1; importer turns these into booleans for checkbox labels
                        break;
                    }
                case ShaderUtil.ShaderPropertyType.Vector:
                    {
                        // Not used by your UI; skip or pack if you add such labels later
                        break;
                    }
                case ShaderUtil.ShaderPropertyType.TexEnv:
                    {
                        // Your web UI doesn't consume textures; skipping keeps JSON clean
                        break;
                    }
            }
        }

        // Compose JSON the web UI expects
        var export = new ExportObject
        {
            name = mat.name,
            properties = props
        };

        string json = JsonUtility.ToJson(export, true);
        EditorGUIUtility.systemCopyBuffer = json;

        string path = EditorUtility.SaveFilePanel("Save Material JSON", Application.dataPath, mat.name + ".json", "json");
        if (!string.IsNullOrEmpty(path))
        {
            File.WriteAllText(path, json);
            AssetDatabase.Refresh();
        }

        EditorUtility.DisplayDialog("Export Material", "Material JSON copied to clipboard and saved.", "OK");
    }

    [Serializable]
    class ExportObject
    {
        public string name;
        public SerializableDict<string, object> properties;
    }

    // Lets JsonUtility serialize a dictionary by flattening to key/value lists
    [Serializable]
    public class SerializableDict<K, V> : Dictionary<K, V>, ISerializationCallbackReceiver
    {
        [SerializeField] private List<K> keys = new List<K>();
        [SerializeField] private List<string> values = new List<string>();

        public void OnBeforeSerialize()
        {
            keys.Clear();
            values.Clear();
            foreach (var kvp in this)
            {
                keys.Add(kvp.Key);
                values.Add(ValueToString(kvp.Value));
            }
        }

        public void OnAfterDeserialize()
        {
            Clear();
            for (int i = 0; i < keys.Count; i++)
            {
                this[keys[i]] = (V)(object)values[i];
            }
        }

        private string ValueToString(object v)
        {
            if (v == null) return "";
            if (v is string s) return s;
            if (v is bool b) return b ? "1" : "0";
            if (v is int i) return i.ToString(CultureInfo.InvariantCulture);
            if (v is float f) return f.ToString("G9", CultureInfo.InvariantCulture);
            if (v is double d) return d.ToString("G17", CultureInfo.InvariantCulture);
            if (v is Color col) return "#" + ColorUtility.ToHtmlStringRGB(col);
            return v.ToString();
        }
    }
}
#endif