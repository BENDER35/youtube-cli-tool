using System.Diagnostics;
using System.Text;
using System.Text.Json;
using Google;
using Google.Apis.YouTube.v3;
using Google.Apis.YouTube.v3.Data;

namespace YtTool;

internal sealed class Config
{
    public string Language { get; set; } = "es";
    public string? LastOutput { get; set; }

    private static string FilePath
    {
        get
        {
            var appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
            var dir = Path.Combine(appData, "YtTool");
            Directory.CreateDirectory(dir);
            return Path.Combine(dir, "config.json");
        }
    }

    public static Config Load()
    {
        try
        {
            return JsonSerializer.Deserialize<Config>(File.ReadAllText(FilePath)) ?? new Config();
        }
        catch
        {
            return new Config();
        }
    }

    public void Save()
    {
        try
        {
            File.WriteAllText(FilePath, JsonSerializer.Serialize(this, new JsonSerializerOptions { WriteIndented = true }));
        }
        catch { /* sin permisos */ }
    }
}

internal sealed class App
{
    private const string Version = "1.0.0";
    private readonly Config _config;
    private readonly GoogleAuth _auth = new();
    private I18n _ui;

    private static readonly Dictionary<string, string> Categories = new()
    {
        ["film"] = "1", ["autos"] = "2", ["music"] = "10", ["pets"] = "15",
        ["sports"] = "17", ["short-movies"] = "18", ["travel"] = "19",
        ["gaming"] = "20", ["people"] = "22", ["comedy"] = "23",
        ["entertainment"] = "24", ["news"] = "25", ["howto"] = "26",
        ["education"] = "27", ["science"] = "28", ["nonprofits"] = "29",
    };

    public App(Config config)
    {
        _config = config;
        _ui = new I18n(config.Language);
    }

    public void Run()
    {
        if (!Dependencies.EnsureAll(_ui, interactive: true))
            Ui.Warn(_ui.T("deps.some_missing"));

        while (true)
        {
            PrintMenu();
            var choice = Ui.Ask(_ui.T("menu.prompt"), "").Trim();
            if (choice is "9" or "q" or "Q")
                break;

            try
            {
                switch (choice)
                {
                    case "1": Upload(); break;
                    case "2": Download(); break;
                    case "3": ListVideos(); break;
                    case "4": Authorize(); break;
                    case "5": Dependencies.EnsureAll(_ui, true); break;
                    case "6": OpenGooglePanel(); break;
                    case "7": ChangeLanguage(); break;
                    case "8": OpenDocs(); break;
                    default:
                        Ui.Warn(_ui.T("common.invalid"));
                        continue;
                }
            }
            catch (GoogleApiException ex)
            {
                HandleApiError(ex);
            }
            catch (Exception ex)
            {
                Ui.Error($"{_ui.T("common.error")}: {ex.Message}");
            }
            Ui.Pause(_ui.T("common.enter"));
        }
        Console.WriteLine(_ui.T("menu.goodbye"));
    }

    private void PrintMenu()
    {
        Ui.Clear();
        Ui.Header(_ui.T("menu.title"), _ui.T("menu.subtitle"), Version);
        var entries = new[]
        {
            ("1", "upload"), ("2", "download"), ("3", "list"), ("4", "auth"),
            ("5", "deps"), ("6", "google"), ("7", "lang"), ("8", "docs"),
        };
        foreach (var (number, key) in entries)
            Console.WriteLine($"  {number}) {_ui.T("menu.opt." + key)}");
        Console.WriteLine($"  9) {_ui.T("menu.opt.exit")}");
        Console.WriteLine(new string('-', 66));
    }

    private void HandleApiError(GoogleApiException ex)
    {
        var text = ex.ToString().ToLowerInvariant();
        if ((int)ex.HttpStatusCode == 401 || text.Contains("invalid_grant"))
        {
            _auth.HandleExpired(_ui);
            return;
        }
        if (text.Contains("quotaexceeded"))
        {
            Ui.Error(_ui.T("errors.quota"));
            return;
        }
        Ui.Error($"YouTube API ({(int)ex.HttpStatusCode}): {ex.Message}");
    }

    private bool EnsureAuthorized()
    {
        if (_auth.Service is not null)
            return true;
        return _auth.Authorize(_ui);
    }

    private void Authorize()
    {
        Console.WriteLine($"\n== {_ui.T("auth.title")} ==");
        if (!_auth.Authorize(_ui))
            return;

        var channelRequest = _auth.Service!.Channels.List("snippet");
        channelRequest.Mine = true;
        var response = channelRequest.Execute();
        var channel = response.Items?.FirstOrDefault();
        if (channel is null)
        {
            Ui.Warn(_ui.T("auth.no_channel"));
            return;
        }
        Ui.Ok(_ui.T("auth.success"));
        Console.WriteLine(_ui.T("auth.channel", ("name", channel.Snippet.Title), ("id", channel.Id)));
    }

    private void Upload()
    {
        Console.WriteLine($"\n== {_ui.T("upload.title")} ==");
        Console.WriteLine($"  {_ui.T("upload.file_hint")}");
        var raw = Ui.Ask(_ui.T("upload.file"), null, true).Trim('"', '\'');
        var path = Environment.ExpandEnvironmentVariables(raw);
        if (!File.Exists(path))
        {
            Ui.Error($"{_ui.T("common.not_found")}: {path}");
            return;
        }

        var title = Ui.Ask(_ui.T("upload.name"), Path.GetFileNameWithoutExtension(path), true);
        if (title.Length > 100) title = title[..100];
        var description = Ui.Ask(_ui.T("upload.desc"), "");
        if (description.Length > 5000) description = description[..5000];
        var tags = Ui.Ask(_ui.T("upload.tags"), "").Split(' ', StringSplitOptions.RemoveEmptyEntries);

        var privacyKey = Ui.AskChoice(_ui.T("upload.privacy"), new[]
        {
            ("1", _ui.T("upload.privacy_public")),
            ("2", _ui.T("upload.privacy_unlisted")),
            ("3", _ui.T("upload.privacy_private")),
        }, "3");
        var privacy = privacyKey switch { "1" => "public", "2" => "unlisted", _ => "private" };

        var category = Ui.Ask(_ui.T("upload.category"), "22");
        category = Categories.GetValueOrDefault(category.ToLowerInvariant(), category);
        var thumbnail = Ui.Ask(_ui.T("upload.thumb"), "").Trim('"', '\'');
        var playlist = Ui.Ask(_ui.T("upload.playlist"), "").Trim();
        var publishRaw = Ui.Ask(_ui.T("upload.publish"), "").Trim();
        string? publishAt = null;
        if (publishRaw.Length > 0)
        {
            if (!DateTimeOffset.TryParse(publishRaw, out var parsed))
            {
                Ui.Warn(_ui.T("common.invalid"));
                return;
            }
            publishAt = parsed.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss'Z'");
            if (privacy != "private")
            {
                Console.WriteLine($"  {_ui.T("upload.publish_hint")}");
                privacy = "private";
            }
        }

        Console.WriteLine($"\n{_ui.T("upload.summary")}");
        Console.WriteLine(new string('=', 66));
        Console.WriteLine($"  {_ui.T("upload.file")}: {path}");
        Console.WriteLine($"  {_ui.T("upload.name")}: {title}");
        Console.WriteLine($"  {_ui.T("upload.privacy")}: {privacy}");
        if (publishAt is not null)
            Console.WriteLine($"  {_ui.T("upload.publish")}: {publishAt}");
        Console.WriteLine(new string('=', 66));

        if (!Ui.Confirm(_ui.T("upload.confirm"), true))
        {
            Console.WriteLine(_ui.T("common.cancel"));
            return;
        }
        if (!EnsureAuthorized())
            return;

        var options = new Uploader.UploadOptions
        {
            FilePath = path,
            Title = title,
            Description = description,
            Tags = tags,
            Privacy = privacy,
            CategoryId = category,
            ThumbnailPath = string.IsNullOrWhiteSpace(thumbnail) ? null : thumbnail,
            PlaylistId = string.IsNullOrWhiteSpace(playlist) ? null : playlist,
            PublishAt = publishAt,
        };

        try
        {
            var video = Uploader.Upload(_auth.Service!, options, _ui);
            if (video is null)
                return;
            Ui.Ok(_ui.T("upload.done"));
            Console.WriteLine(_ui.T("upload.video_id", ("id", video.Id)));
            Console.WriteLine($"  https://youtu.be/{video.Id}");
        }
        catch (GoogleApiException ex) when ((int)ex.HttpStatusCode == 401)
        {
            if (_auth.HandleExpired(_ui))
            {
                var video = Uploader.Upload(_auth.Service!, options, _ui);
                if (video is not null)
                {
                    Ui.Ok(_ui.T("upload.done"));
                    Console.WriteLine($"  https://youtu.be/{video.Id}");
                }
            }
        }
    }

    private void Download()
    {
        var ytdlp = Dependencies.FindYtDlp();
        if (ytdlp is null)
        {
            Ui.Error(_ui.T("deps.some_missing"));
            return;
        }

        Console.WriteLine($"\n== {_ui.T("download.title")} ==");
        var url = Ui.Ask(_ui.T("download.url"), null, true).Trim('"', '\'');
        var kind = Ui.AskChoice(_ui.T("download.kind"), new[]
        {
            ("1", _ui.T("download.kind_video")),
            ("2", _ui.T("download.kind_audio")),
            ("3", _ui.T("download.kind_subs")),
        }, "1");
        var quality = Ui.Ask(_ui.T("download.quality"), "best");
        var defaultDir = _config.LastOutput ?? DefaultDownloadDir();
        var output = Ui.Ask(_ui.T("download.output"), defaultDir).Trim('"', '\'');
        _config.LastOutput = output;
        _config.Save();

        Downloader.Download(ytdlp, Dependencies.FindFfmpeg(), url, kind, quality, output, _ui);
    }

    private void ListVideos()
    {
        Console.WriteLine($"\n== {_ui.T("list.title")} ==");
        if (!EnsureAuthorized())
            return;

        var channels = _auth.Service!.Channels.List("contentDetails");
        channels.Mine = true;
        var channelResponse = channels.Execute();
        var channel = channelResponse.Items?.FirstOrDefault();
        if (channel is null)
        {
            Ui.Warn(_ui.T("errors.no_channel"));
            return;
        }

        var uploads = channel.ContentDetails.RelatedPlaylists.Uploads;
        var request = _auth.Service.PlaylistItems.List("snippet");
        request.PlaylistId = uploads;
        request.MaxResults = 50;
        var response = request.Execute();

        if (response.Items is null || response.Items.Count == 0)
        {
            Console.WriteLine(_ui.T("list.empty"));
            return;
        }

        Console.WriteLine(_ui.T("list.header"));
        foreach (var item in response.Items)
        {
            var snippet = item.Snippet;
            Console.WriteLine($"  {snippet.PublishedAtDateTimeOffset:yyyy-MM-dd}  {snippet.ResourceId.VideoId}  {snippet.Title}");
        }
    }

    private void OpenGooglePanel()
    {
        Console.WriteLine($"\n== {_ui.T("google.title")} ==");
        Console.WriteLine($"  {_ui.T("google.opening")}");
        GoogleAuth.OpenPanel();
        Console.WriteLine($"  {GoogleAuth.PanelUrl}");
    }

    private void ChangeLanguage()
    {
        var choice = Ui.AskChoice(_ui.T("lang.title"), new[]
        {
            ("1", "Español"), ("2", "English"), ("3", "Asturianu"),
        }, _ui.Lang switch { "en" => "2", "ast" => "3", _ => "1" });

        var lang = choice switch { "2" => "en", "3" => "ast", _ => "es" };
        _config.Language = lang;
        _config.Save();
        _ui = new I18n(lang);
        Ui.Ok(_ui.T("common.done"));
    }

    private void OpenDocs()
    {
        var docs = new[]
        {
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "YouTubeTool", "docs"),
            Path.Combine(AppContext.BaseDirectory, "docs"),
        }.FirstOrDefault(Directory.Exists);

        if (docs is null)
        {
            Ui.Warn($"{_ui.T("common.not_found")}: docs");
            return;
        }

        try
        {
            Process.Start(new ProcessStartInfo(docs) { UseShellExecute = true });
        }
        catch
        {
            Console.WriteLine($"  {docs}");
        }
    }

    private static string DefaultDownloadDir()
    {
        var downloads = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads");
        if (Directory.Exists(downloads))
            return Path.Combine(downloads, "YouTubeTool");
        var videos = Environment.GetFolderPath(Environment.SpecialFolder.MyVideos);
        return Path.Combine(videos, "YouTubeTool");
    }
}

internal static class Program
{
    private static void Main()
    {
        try { Console.OutputEncoding = Encoding.UTF8; } catch { /* consola antigua */ }
        Console.Title = "YouTube Toolkit";

        var config = Config.Load();
        var app = new App(config);
        app.Run();
    }
}
