# YouTube setup tutorial

*Connect YouTube Toolkit to the official YouTube API and publish your first video*

**YouTube Toolkit v1.0.0** · English · 2026

> The images in this tutorial are educational illustrations: Google's interface may change slightly over time.

## Contents

- 1. Before you start
- 2. Create the Google Cloud project
- 3. Enable YouTube Data API v3
- 4. Configure the OAuth consent screen
- 5. Create desktop credentials
- 6. Authorise your account
- 7. Upload your first video
- 8. Downloading and other features
- 9. If the key expires or is revoked
- 10. Limits, quota and good practices
- Final checklist
- Frequently asked questions

---

## 1. Before you start

This guide walks you step by step from scratch to publishing your first YouTube video with the official API. You do not need programming skills: just create a Google Cloud project, download a credentials file and authorise your account.

You only do this once. Afterwards you can upload videos from the interactive menu or with a single command.

- A Google account with a YouTube channel.
- A browser signed in to Google (Chrome recommended).
- A video in MP4, MOV or WebM (up to 256 GB or 12 hours).
- Internet access and about 10 minutes.

![Full flow: project, API, credentials, authorisation and upload.](img/en/01_flow.png)

*Full flow: project, API, credentials, authorisation and upload.*

## 2. Create the Google Cloud project

Google Cloud groups every service inside a project. The YouTube API and your credentials will live in that project.

- Open https://console.cloud.google.com/ and sign in with your account.
- Accept the terms of service the first time.
- Use the project selector in the top bar and choose “New project”.
- Enter a clear name, for example “youtube-toolkit”, and click “Create”.
- Wait a few seconds and check that the top selector shows the new project.

![“New project” dialog in Google Cloud.](img/en/02_project.png)

*“New project” dialog in Google Cloud.*

> **Tip:** Write down the project ID: Google sometimes uses it instead of the name.

## 3. Enable YouTube Data API v3

The API is disabled by default. You must enable it explicitly in the project before the credentials can use it.

- In the side menu open “APIs & Services” and then “Library”.
- Search for “YouTube Data API v3”.
- Open the result and click “Enable”.
- Wait until the console confirms the API is active.

![YouTube Data API v3 page with the “Enable” button.](img/en/03_api.png)

*YouTube Data API v3 page with the “Enable” button.*

> **Important:** If you enable the API in another project the credentials will not work. Always check the top selector.

## 4. Configure the OAuth consent screen

The consent screen is what users see when they authorise the app. For a personal tool, keep it in “Testing” mode and add your own account as a test user.

- Go to “APIs & Services” → “OAuth consent screen”.
- Choose the user type “External” and click “Create”.
- Fill in the app name, support email and developer email.
- Under “Test users” click “Add users” and enter your own Google account.
- Save the changes. You do not need to publish the app.

![Consent screen with a test user added.](img/en/04_consent.png)

*Consent screen with a test user added.*

> **Important:** In Testing mode the token expires after 7 days. YouTube Toolkit detects it, opens the Google panel and offers to renew it. Publish the app to avoid this (verification may be required).

## 5. Create desktop credentials

Credentials identify your application. The right type for this program is “Desktop app”, because it opens the browser and listens for the response on your own computer.

- Go to “APIs & Services” → “Credentials”.
- Click “Create credentials” → “OAuth client ID”.
- Select “Desktop app” as the application type.
- Give it a name, for example “YouTube Toolkit”, and click “Create”.
- Click “Download JSON” on the row of the new credential.
- Save the file as client_secret.json in the program folder.

![Creating an OAuth client ID of type “Desktop app”.](img/en/05_credentials.png)

*Creating an OAuth client ID of type “Desktop app”.*

> **Tip:** On Windows you can also store it in %APPDATA%\YtTool\client_secret.json.

> **Important:** Never share client_secret.json or upload it to a repository. It contains your application key.

## 6. Authorise your account

When authorising, the program opens the browser, asks for permission to upload videos and stores a local token. That token avoids signing in every time.

On Linux and macOS run ./yt auth. On Windows open yt-tool.exe and choose option 4 from the menu.

- Choose the account that owns the YouTube channel.
- Accept the upload and read permissions.
- When it finishes you will see the channel name and the token saved in token.json.

```bash
./yt auth
# or, on Windows:
yt-tool.exe   -> option 4
```

![Browser authorisation and terminal confirmation.](img/en/06_auth.png)

*Browser authorisation and terminal confirmation.*

> **Important:** If you see “Access blocked”, go back to the consent screen and add your account as a test user.

## 7. Upload your first video

Everything is ready. The easiest way is the interactive menu: option 1, drag the video, type the title and choose the privacy setting.

You can also use the command line, which is handy for automating several uploads.

- Private: only you can see it. The safest option for testing.
- Unlisted: anyone with the link can watch it.
- Public: it appears on your channel and in search.
- You can add a thumbnail, tags, category, playlist and schedule publication.

```bash
./yt upload my_video.mp4 --title "My first video" --privacy unlisted
```

> **Tip:** Each upload costs about 1600 quota units. The free quota allows roughly 6 uploads per day.

## 8. Downloading and other features

The menu also downloads video, audio and subtitles through yt-dlp. On first use it checks for FFmpeg and installs it automatically.

- Option 2: download MP4 video, MP3 audio only or video with subtitles.
- Option 3: list the videos on your channel.
- Option 5: check and install dependencies.
- Option 6: open the Google admin panel.

```bash
./yt download "https://youtu.be/ID" -q 1080 --subs -o downloads
```

## 9. If the key expires or is revoked

When the token is no longer valid, Google returns invalid_grant. YouTube Toolkit detects it automatically: it opens the Google Cloud panel in your browser, deletes the old token and asks whether to authorise again.

You do not need to create new credentials. Usually authorising again with the same client_secret.json is enough.

- Accept the re-authorisation when the program offers it.
- If the browser does not open, visit https://console.cloud.google.com/apis/credentials manually.
- Check that you are still a test user on the consent screen.
- If you published the app, the token no longer expires every 7 days.

![Google Cloud credentials panel.](img/en/05_credentials.png)

*Google Cloud credentials panel.*

> **Important:** If you delete the project or the client ID, you will need a new client_secret.json and must authorise again.

## 10. Limits, quota and good practices

The free API has a daily limit of 10,000 units. One upload costs about 1600, so the practical limit is roughly 6 uploads per day. Quota resets at midnight Pacific time.

- Upload only your own content or content you have rights to use.
- Videos longer than 15 minutes require a verified account.
- Maximum size per video: 256 GB or 12 hours.
- Never automate username/password login: always use OAuth.
- Keep yt-dlp updated so downloads keep working.

> **Tip:** You can request more quota in Google Cloud, but it requires explaining your use case and may take days.

## Final checklist

- [ ] Project created in Google Cloud.
- [ ] YouTube Data API v3 enabled in that project.
- [ ] Consent screen configured and account added as a test user.
- [ ] OAuth credential of type “Desktop app” created.
- [ ] client_secret.json saved next to the program.
- [ ] ./yt auth completed and channel shown correctly.
- [ ] Test video uploaded as private or unlisted.
- [ ] Token and client_secret.json kept out of any public repository.

## Frequently asked questions

**Can I use my personal account?**

Yes. It only needs a YouTube channel. If it does not have one, YouTube will ask you to create it the first time.

**Does access expire every week?**

In Testing mode it does. Publish the app or authorise again whenever the tool asks.

**Does it work offline?**

No. Both uploading and downloading need internet.

**Can I upload several videos at once?**

Yes, with the command line or a loop in the script. Respect the daily quota.

**Where is the token stored?**

In token.json next to the program, or in %APPDATA%\YtTool for the .NET version.
