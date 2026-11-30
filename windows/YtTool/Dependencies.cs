using System.Diagnostics;
using System.IO.Compression;
using System.Net.Http;

namespace YtTool;

/// <summary>Comprueba y, si falta, instala yt-dlp y FFmpeg.</summary>
public static class Dependencies
{
    private const string YtDlpUrl = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe";
    private const string FfmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip";

    public static string ToolsDir
    {
        get
        {
            var baseDir = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            var dir = Path.Combine(baseDir, "YtTool", "bin");
            Directory.CreateDirectory(dir);
            return dir;
        }
    }

    public static string YtDlpFileName => OperatingSystem.IsWindows() ? "yt-dlp.exe" : "yt-dlp";
    public static string FfmpegFileName => OperatingSystem.IsWindows() ? "ffmpeg.exe" : "ffmpeg";

    public static string? FindYtDlp()
    {
        var local = Path.Combine(ToolsDir, YtDlpFileName);
        if (File.Exists(local)) return local;
        return FindOnPath(YtDlpFileName) ?? FindOnPath("yt-dlp");
    }

    public static string? FindFfmpeg()
    {
        var local = Path.Combine(ToolsDir, FfmpegFileName);
        if (File.Exists(local)) return local;
        return FindOnPath(FfmpegFileName) ?? FindOnPath("ffmpeg");
    }

    private static string? FindOnPath(string name)
    {
        var path = Environment.GetEnvironmentVariable("PATH") ?? "";
        foreach (var dir in path.Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            try
            {
                var candidate = Path.Combine(dir, name);
                if (File.Exists(candidate)) return candidate;
            }
            catch { /* ruta inválida */ }
        }
        return null;
    }

    public static bool EnsureAll(I18n ui, bool interactive)
    {
        var ytdlp = FindYtDlp();
        var ffmpeg = FindFfmpeg();
        var missing = new List<string>();

        Console.WriteLine($"\n== {ui.T("deps.title")} ==");
        Report(ui, ui.T("deps.ytdlp"), ytdlp is not null, ref missing, "ytdlp");
        Report(ui, ui.T("deps.ffmpeg"), ffmpeg is not null, ref missing, "ffmpeg");

        if (missing.Count == 0)
        {
            Ui.Ok(ui.T("deps.all_ok"));
            return true;
        }

        Ui.Warn(ui.T("deps.some_missing"));
        if (!interactive)
            return false;
        if (!Ui.Confirm(ui.T("deps.install_prompt"), true))
            return false;

        foreach (var item in missing)
        {
            try
            {
                if (item == "ytdlp")
                {
                    Console.WriteLine(ui.T("common.installing", ("name", "yt-dlp")));
                    InstallYtDlp();
                    Ui.Ok(ui.T("common.install_ok", ("name", "yt-dlp")));
                }
                else
                {
                    Console.WriteLine(ui.T("common.installing", ("name", "FFmpeg")));
                    InstallFfmpeg();
                    Ui.Ok(ui.T("common.install_ok", ("name", "FFmpeg")));
                }
            }
            catch (Exception ex)
            {
                Ui.Error($"{ui.T("common.install_fail", ("name", item))} {ex.Message}");
                if (OperatingSystem.IsWindows())
                    Console.WriteLine(ui.T("common.manual", ("cmd", item == "ffmpeg"
                        ? "winget install Gyan.FFmpeg"
                        : "winget install yt-dlp.yt-dlp")));
            }
        }
        return FindYtDlp() is not null && FindFfmpeg() is not null;
    }

    private static void Report(I18n ui, string name, bool ok, ref List<string> missing, string key)
    {
        var mark = ok ? ui.T("deps.item.ok") : ui.T("deps.item.missing");
        Console.WriteLine($"  [{mark,-7}] {name}");
        if (!ok) missing.Add(key);
    }

    private static void InstallYtDlp()
    {
        if (!OperatingSystem.IsWindows())
            throw new PlatformNotSupportedException("Descarga yt-dlp desde https://github.com/yt-dlp/yt-dlp/releases");
        DownloadFile(YtDlpUrl, Path.Combine(ToolsDir, "yt-dlp.exe"));
    }

    private static void InstallFfmpeg()
    {
        if (!OperatingSystem.IsWindows())
            throw new PlatformNotSupportedException("Instala FFmpeg con el gestor de paquetes del sistema");
        var zipPath = Path.Combine(ToolsDir, "ffmpeg.zip");
        DownloadFile(FfmpegUrl, zipPath);
        using var archive = ZipFile.OpenRead(zipPath);
        foreach (var entry in archive.Entries)
        {
            var name = Path.GetFileName(entry.FullName);
            if (name is "ffmpeg.exe" or "ffprobe.exe")
                entry.ExtractToFile(Path.Combine(ToolsDir, name), true);
        }
        File.Delete(zipPath);
        if (FindFfmpeg() is null)
            throw new IOException("FFmpeg no quedó instalado correctamente");
    }

    private static void DownloadFile(string url, string destination)
    {
        using var client = new HttpClient { Timeout = TimeSpan.FromMinutes(15) };
        using var response = client.Send(
            new HttpRequestMessage(HttpMethod.Get, url),
            HttpCompletionOption.ResponseHeadersRead
        );
        response.EnsureSuccessStatusCode();
        var total = response.Content.Headers.ContentLength ?? 0;
        using var input = response.Content.ReadAsStream();
        using var output = File.Create(destination);
        var buffer = new byte[256 * 1024];
        long done = 0;
        int read;
        while ((read = input.Read(buffer, 0, buffer.Length)) > 0)
        {
            output.Write(buffer, 0, read);
            done += read;
            if (total > 0 && !Console.IsOutputRedirected)
                Console.Write($"\r  {done * 100 / total,3}%  ({done / 1048576} MB)");
        }
        Console.WriteLine();
    }
}
