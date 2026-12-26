# Publishing Setup (Official APIs Only)

The current app generates an MP4 and platform captions. It does **not** upload or publish.

## Status
- [x] Generate video and captions locally
- [ ] YouTube Shorts: official YouTube Data API OAuth integration
- [ ] Facebook Page Reels: official Meta Graph API integration
- [ ] TikTok: official Content Posting API integration
- [ ] End-to-end tests with accounts authorized by their owner

## Before enabling publishing
A parent or guardian should supervise any developer registration, account authorization, and public posting.

- **YouTube:** a channel owner must authorize the app through Google OAuth with the upload scope. See [YouTube video uploads](https://developers.google.com/youtube/data/guides/uploading_a_video) and [videos.insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert).
- **Facebook Reels:** a Page administrator with the required Page task must authorize the app and grant the permissions required to publish Page content. See [Page Video Reels](https://developers.facebook.com/docs/graph-api/reference/page/video_reels) and [Page Videos](https://developers.facebook.com/docs/graph-api/reference/page/videos).
- **TikTok:** the account owner must authorize the app for the required Content Posting API scope. Direct posts from an app that has not passed TikTok's audit are restricted to private viewing. See [Content Posting API](https://developers.tiktok.com/docs/en/content-posting-api-overview).

## Security rules
- Never put passwords, OAuth tokens, API secrets, or downloaded credential files in GitHub.
- Never send credentials in a chat.
- Use only official OAuth authorization and platform APIs; do not automate website logins or scrape upload forms.
- Keep publishing disabled until each platform's app approval, scopes, and account authorization are confirmed.
- Show the target account, caption, visibility, and video preview before a human confirms each post.
- Record each platform's upload result separately; a failure on one platform must not silently be reported as success on the others.

## Current safe workflow
1. Generate the MP4 and captions with the existing CLI.
2. Review the video and captions.
3. A parent/guardian or account owner publishes using each platform's official app until the official API integrations are implemented and approved.

This checklist is preparation only; it does not claim that any account is connected or that publishing is automated.
