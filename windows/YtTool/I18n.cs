using System.Reflection;
using System.Text.Json;

namespace YtTool;

/// <summary>Cadenas de la interfaz en español, inglés y asturiano.</summary>
public sealed class I18n
{
    private readonly Dictionary<string, string> _data;
    private readonly Dictionary<string, string> _fallback;

    public string Lang { get; }
    public static readonly string[] Available = { "es", "en", "ast" };
    public static readonly Dictionary<string, string> Names = new()
    {
        ["es"] = "Español",
        ["en"] = "English",
        ["ast"] = "Asturianu",
    };

    public I18n(string? lang)
    {
        Lang = lang is "es" or "en" or "ast" ? lang : "es";
        _data = Load(Lang);
        _fallback = Load("es");
    }

    private static Dictionary<string, string> Load(string lang)
    {
        var assembly = Assembly.GetExecutingAssembly();
        using var stream = assembly.GetManifestResourceStream($"locales.{lang}.json");
        if (stream is null)
            return new Dictionary<string, string>();
        return JsonSerializer.Deserialize<Dictionary<string, string>>(stream)
               ?? new Dictionary<string, string>();
    }

    public string T(string key, params (string Key, string Value)[] args)
    {
        var text = _data.GetValueOrDefault(key) ?? _fallback.GetValueOrDefault(key) ?? key;
        foreach (var (keyName, value) in args)
            text = text.Replace("{" + keyName + "}", value);
        return text;
    }
}
