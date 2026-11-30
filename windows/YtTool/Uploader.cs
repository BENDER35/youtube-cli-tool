using Google.Apis.Upload;
using Google.Apis.YouTube.v3;
using Google.Apis.YouTube.v3.Data;

namespace YtTool;

/// <summary>Subida reanudable con metadatos, miniatura y playlist.</summary>
public static class Uploader
{
    public sealed class UploadOptions
    {
        public required string FilePath { get; init; }
        public required string Title { get; init; }
        public string Description { get; init; } = "";
        public string[] Tags { get; init; } = Array.Empty<string>();
        public string Privacy { get; init; } = "private";
        public string CategoryId { get; init; } = "22";
        public string? ThumbnailPath { get; init; }
        public string? PlaylistId { get; init; }
        public string? PublishAt { get; init; }
    }

    public static Video? Upload(YouTubeService service, UploadOptions options, I18n ui)
    {
        var info = new FileInfo(options.FilePath);
        if (!info.Exists)
            throw new FileNotFoundException(options.FilePath);

        var body = new Video
        {
            Snippet = new VideoSnippet
            {
                Title = options.Title,
                Description = options.Description,
                Tags = options.Tags,
                CategoryId = options.CategoryId,
            },
            Status = new VideoStatus
            {
                PrivacyStatus = options.Privacy,
                SelfDeclaredMadeForKids = false,
            },
        };
        if (!string.IsNullOrWhiteSpace(options.PublishAt))
            body.Status.PublishAtDateTimeOffset = DateTimeOffset.Parse(options.PublishAt).ToUniversalTime();

        using var stream = new FileStream(options.FilePath, FileMode.Open, FileAccess.Read);
        var request = service.Videos.Insert(body, "snippet,status", stream, "video/*");
        request.ChunkSize = 8 * 1024 * 1024;

        var total = info.Length;
        var lastPercent = -1;
        request.ProgressChanged += progress =>
        {
            if (progress.Status != UploadStatus.Uploading || total <= 0)
                return;
            var percent = (int)(progress.BytesSent * 100 / total);
            if (percent == lastPercent)
                return;
            lastPercent = percent;
            if (Console.IsOutputRedirected)
            {
                if (percent % 10 == 0)
                    Console.WriteLine($"  {ui.T("upload.progress")}: {percent}%");
            }
            else
            {
                Console.Write($"\r  {ui.T("upload.progress")}: {percent,3}%  ({progress.BytesSent / 1048576} MB / {total / 1048576} MB)");
            }
        };

        var result = request.Upload();
        if (!Console.IsOutputRedirected)
            Console.WriteLine();

        if (result.Exception is not null)
            throw result.Exception;

        var video = request.ResponseBody ?? throw new InvalidOperationException("YouTube no devolvió el vídeo subido.");

        if (!string.IsNullOrWhiteSpace(options.ThumbnailPath))
        {
            try
            {
                using var thumb = File.OpenRead(options.ThumbnailPath);
                service.Thumbnails.Set(video.Id, thumb, "image/jpeg").Upload();
                Ui.Ok(ui.T("upload.thumb_ok"));
            }
            catch (Exception ex)
            {
                Ui.Warn($"{ui.T("upload.thumb_fail")} {ex.Message}");
            }
        }

        if (!string.IsNullOrWhiteSpace(options.PlaylistId))
        {
            try
            {
                service.PlaylistItems.Insert(new PlaylistItem
                {
                    Snippet = new PlaylistItemSnippet
                    {
                        PlaylistId = options.PlaylistId,
                        ResourceId = new ResourceId
                        {
                            Kind = "youtube#video",
                            VideoId = video.Id,
                        },
                    },
                }, "snippet").Execute();
                Ui.Ok(ui.T("upload.playlist_ok", ("id", options.PlaylistId)));
            }
            catch (Exception ex)
            {
                Ui.Warn($"{ui.T("upload.playlist_fail")} {ex.Message}");
            }
        }

        return video;
    }
}
