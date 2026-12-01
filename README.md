# VoiceIt public deployment bundle

This bundle is configured for Render Blueprint deployment as one Docker web service, serving both the web app and API on one public HTTPS origin.

## Deploy steps
1. Create a Git repository for the project and upload these four files: `Dockerfile`, `render.yaml`, `server.py`, `requirements.txt`, `voiceit_connected.html`.
2. In Render, choose **New → Blueprint** and connect the repository containing `render.yaml`.
3. Review the service and deploy. Render will build the Docker image, including FFmpeg.
4. When the deployment finishes, open the generated `https://voiceit-....onrender.com` address. The `/health` route should return `{"ok":true,"service":"VoiceIt"}` and `/docs` opens the API docs.

## Free-tier notes
Render free services sleep after about 15 minutes without traffic and can take around a minute to wake up. Free services can restart and should be used for demos, not production. Uploaded files are processed temporarily and are not stored.

## Limitations
This demo applies audio effects (pitch/speed/filter/echo). It is not AI voice cloning or exact character/celebrity impersonation. The upload limit is 20 MB; processing timeout is 90 seconds. Before public production, add user authentication, request limits, abuse protections, and strict CORS settings.
