namespace YtTool;

/// <summary>Entrada y salida por consola, compatible con Windows y Linux.</summary>
public static class Ui
{
    public static void Clear()
    {
        if (Console.IsOutputRedirected)
            return;
        try { Console.Clear(); } catch { /* consola sin soporte */ }
    }

    public static string Ask(string label, string? defaultValue = null, bool required = false)
    {
        var suffix = string.IsNullOrEmpty(defaultValue) ? "" : $" [{defaultValue}]";
        while (true)
        {
            Console.Write($"{label}{suffix}: ");
            var value = Console.ReadLine()?.Trim() ?? "";
            if (value.Length > 0)
                return value;
            if (defaultValue is not null)
                return defaultValue;
            if (!required)
                return "";
            Console.WriteLine("  (obligatorio)");
        }
    }

    public static string AskChoice(string label, (string Key, string Text)[] options, string defaultValue = "1")
    {
        Console.WriteLine();
        Console.WriteLine(label);
        foreach (var option in options)
            Console.WriteLine($"  {option.Key}) {option.Text}");
        while (true)
        {
            var value = Ask("  >", defaultValue);
            if (options.Any(o => o.Key == value))
                return value;
            Console.WriteLine("  Opción no válida / Invalid option / Opción non válida");
        }
    }

    public static bool Confirm(string label, bool defaultYes = true)
    {
        var value = Ask($"{label} [s/n]", defaultYes ? "s" : "n").ToLowerInvariant();
        return value is "s" or "si" or "sí" or "y" or "yes";
    }

    public static void Pause(string text)
    {
        Console.Write($"\n{text}");
        Console.ReadLine();
    }

    public static void Header(string title, string subtitle, string version)
    {
        Console.WriteLine("=" + new string('=', 65));
        Console.WriteLine($"  {title}  v{version}");
        Console.WriteLine($"  {subtitle}");
        Console.WriteLine("=" + new string('=', 65));
    }

    public static void Ok(string text) => Console.WriteLine($"  [OK] {text}");
    public static void Warn(string text) => Console.WriteLine($"  [!]  {text}");
    public static void Error(string text) => Console.WriteLine($"  [X]  {text}");
}
