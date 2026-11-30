using System.Diagnostics;
using Google.Apis.Auth.OAuth2;
using Google.Apis.Services;
using Google.Apis.Util.Store;
using Google.Apis.YouTube.v3;

namespace YtTool;

/// <summary>OAuth 2.0 con la API oficial de YouTube Data v3.</summary>
public sealed class GoogleAuth
{
    public static readonly string[] Scopes =
    {
        YouTubeService.Scope.YoutubeUpload,
        YouTubeService.Scope.YoutubeReadonly,
    };

    public const string PanelUrl = "https://console.cloud.google.com/apis/credentials";

    public string ToolsDir { get; }
    public string TokenDir { get; }
    public string ClientSecretPath { get; private set; }
    public YouTubeService? Service { get; private set; }

    public GoogleAuth()
    {
        var appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
        ToolsDir = Path.Combine(appData, "YtTool");
        TokenDir = Path.Combine(ToolsDir, "token");
        Directory.CreateDirectory(ToolsDir);
        ClientSecretPath = ResolveClientSecret();
    }

    private string ResolveClientSecret()
    {
        var env = Environment.GetEnvironmentVariable("YT_CLIENT_SECRET");
        var candidates = new[]
        {
            env,
            Path.Combine(AppContext.BaseDirectory, "client_secret.json"),
            Path.Combine(ToolsDir, "client_secret.json"),
        };
        foreach (var candidate in candidates)
            if (!string.IsNullOrWhiteSpace(candidate) && File.Exists(candidate))
                return candidate;
        return Path.Combine(ToolsDir, "client_secret.json");
    }

    /// <summary>Autoriza la cuenta. Devuelve false si no hay credenciales o el usuario cancela.</summary>
    public bool Authorize(I18n ui)
    {
        ClientSecretPath = ResolveClientSecret();
        if (!File.Exists(ClientSecretPath))
        {
            Ui.Error(ui.T("errors.no_client_secret"));
            Console.WriteLine($"  {ui.T("google.opening")}");
            OpenPanel();
            return false;
        }

        try
        {
            using var stream = File.OpenRead(ClientSecretPath);
            var secrets = GoogleClientSecrets.FromStream(stream).Secrets;
            var store = new FileDataStore(TokenDir, true);
            var credential = GoogleWebAuthorizationBroker.AuthorizeAsync(
                secrets,
                Scopes,
                "default",
                CancellationToken.None,
                store,
                new LocalServerCodeReceiver()
            ).GetAwaiter().GetResult();

            Service = new YouTubeService(new BaseClientService.Initializer
            {
                HttpClientInitializer = credential,
                ApplicationName = "YouTube Toolkit",
            });
            return true;
        }
        catch (Exception ex) when (IsInvalidGrant(ex))
        {
            HandleExpired(ui);
            return Service is not null;
        }
        catch (Exception ex)
        {
            Ui.Error($"{ui.T("common.error")}: {ex.Message}");
            return false;
        }
    }

    public static bool IsInvalidGrant(Exception ex)
    {
        var text = ex.ToString().ToLowerInvariant();
        return text.Contains("invalid_grant") || text.Contains("expired or revoked");
    }

    /// <summary>Abre el panel de Google Cloud, borra el token y ofrece reautorizar.</summary>
    public bool HandleExpired(I18n ui)
    {
        Console.WriteLine();
        Ui.Warn(ui.T("auth.expired"));
        OpenPanel();
        try
        {
            if (Directory.Exists(TokenDir))
                foreach (var file in Directory.GetFiles(TokenDir))
                    File.Delete(file);
        }
        catch { /* token bloqueado */ }

        Console.Write($"{ui.T("auth.reauth")} [{ui.T("common.yes")}/{ui.T("common.no")}]: ");
        var answer = Console.ReadLine()?.Trim().ToLowerInvariant();
        if (answer is "s" or "si" or "sí" or "y" or "yes")
            return Authorize(ui);
        return false;
    }

    public static void OpenPanel() => OpenUrl(PanelUrl);

    public static void OpenUrl(string url)
    {
        try
        {
            Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
        catch
        {
            Console.WriteLine($"  Abre esta URL: {url}");
        }
    }
}
