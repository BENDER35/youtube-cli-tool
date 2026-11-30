using System.Diagnostics;
using System.Text;

namespace YtTool;

/// <summary>Envoltorio de yt-dlp para descargar vídeo, audio y subtítulos.</summary>
public static class Downloader
{
    public static int Download(
        string ytdlp,
        string? ffmpeg,
        string url,
        string kind,
        string quality,
        string outputDir,
        I18n ui)
    {
        Directory.CreateDirectory(outputDir);
        var args = new List<string>
        {
            "--newline",
            "--no-warnings",
            "--no-playlist",
            "--retries", "5",
            "-o", Path.Combine(outputDir, "%(title).150B [%(id)s].%(ext)s"),
        };

        if (kind == "2")
        {
            args.AddRange(new[] { "-x", "--audio-format", "mp3", "--audio-quality", "192" });
        }
        else
        {
            args.AddRange(new[] { "-f", QualityFormat(quality), "--merge-output-format", "mp4" });
        }

        if (kind == "3")
        {
            args.AddRange(new[]
            {
                "--write-subs", "--write-auto-subs",
                "--sub-langs", "es.*,en.*",
                "--sub-format", "srt/vtt/best",
            });
        }

        if (!string.IsNullOrEmpty(ffmpeg))
            args.AddRange(new[] { "--ffmpeg-location", Path.GetDirectoryName(ffmpeg)! });

        args.Add(url);

        var start = DateTime.Now;
        var startInfo = new ProcessStartInfo
        {
            FileName = ytdlp,
            UseShellExecute = false,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            CreateNoWindow = true,
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
        };
        foreach (var arg in args)
            startInfo.ArgumentList.Add(arg);

        Console.WriteLine(ui.T("download.starting"));
        using var process = new Process { StartInfo = startInfo };
        process.OutputDataReceived += (_, e) =>
        {
            if (!string.IsNullOrWhiteSpace(e.Data))
                Console.WriteLine($"  {e.Data}");
        };
        process.ErrorDataReceived += (_, e) =>
        {
            if (!string.IsNullOrWhiteSpace(e.Data))
                Console.WriteLine($"  {e.Data}");
        };
        process.Start();
        process.BeginOutputReadLine();
        process.BeginErrorReadLine();
        process.WaitForExit();

        if (process.ExitCode != 0)
        {
            Ui.Error($"{ui.T("common.error")}: yt-dlp ({process.ExitCode})");
            return process.ExitCode;
        }

        Console.WriteLine(ui.T("download.done"));
        var files = new DirectoryInfo(outputDir)
            .GetFiles()
            .Where(f => f.LastWriteTime >= start.AddSeconds(-5))
            .OrderBy(f => f.LastWriteTime)
            .ToList();
        if (files.Count > 0)
        {
            Console.WriteLine(ui.T("download.folder", ("path", outputDir)));
            foreach (var file in files)
                Console.WriteLine($"  - {file.Name}");
        }
        return 0;
    }

    private static string QualityFormat(string quality)
    {
        if (quality is "best" or "max")
            return "bestvideo*+bestaudio/best";
        var digits = new string(quality.Where(char.IsDigit).ToArray());
        if (digits.Length == 0)
            return "bestvideo*+bestaudio/best";
        return $"bestvideo[height<={digits}]+bestaudio/best[height<={digits}]";
    }
}
