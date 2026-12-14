# Optional: generate the opening with Higgsfield

Start with Seedance. Use Kling only if you want a comparison. Both feed the same local render recipe; neither is required. A Higgsfield web subscription and API balance are separate. Check the model quotation and account availability before creating a paid request.

1. Open the [Higgsfield Console](https://console.higgsfield.ai), choose a **production** Seedance image-to-video model and open its model API example. Copy that exact endpoint and JSON body to your ignored local work area. Do not guess the model slug or reuse a Kling payload. For the reference use an original, non-sensitive image from your own project; never send client footage or credentials. Use the same reference, prompt, and nearest supported portrait settings for Kling.
2. Set your API key ID and secret in your shell, not in a tracked file. The successful POST is a paid generation, not a dry run. Paste the exact model-specific path from the console below, without the domain or leading slash. Keep the idempotency key for retries of the same request only; do not blindly submit a second paid request on an ambiguous timeout.

```bash
mkdir -p work
# Place the exact model-specific request JSON at work/payload.json.
read -rp 'Model endpoint path: ' MODEL_PATH
read -rp 'Idempotency key (unique for this request): ' REQUEST_KEY
curl --silent --show-error --fail-with-body --max-time 30 \
  --url "https://api.higgsfield.ai/${MODEL_PATH}" \
  -H "Authorization: Key ${HF_API_KEY_ID}:${HF_API_KEY_SECRET}" \
  -H "Idempotency-Key: ${REQUEST_KEY}" \
  -H 'Content-Type: application/json' \
  --data-binary @work/payload.json -o work/submission.json
```

3. Keep the request ID. For status use the status URL returned in the response only after checking that it is HTTPS on the exact host `api.higgsfield.ai`. Poll according to the provider's intervals; once completed, read the returned `video.url` and download it separately without an authorization header. Pass the local MP4 as the renderer's intro. A failed, canceled, or moderated job has no usable intro; keep the existing local intro. Avoid storing signed URLs or API keys in Git.
   To check and retrieve a result with jq installed (run the status check again only after the recommended polling interval):

   ```bash
   STATUS_URL=$(jq -er '.status_url | select(startswith("https://api.higgsfield.ai/requests/"))' work/submission.json) &&
   curl --silent --show-error --fail-with-body --max-time 30 \
     -H "Authorization: Key ${HF_API_KEY_ID}:${HF_API_KEY_SECRET}" \
     --url "$STATUS_URL" -o work/status.json &&
   jq -r '.status' work/status.json

   # Only downloads after the API reports completed. No API key is sent to the media host.
   VIDEO_URL=$(jq -er 'select(.status == "completed") | .video.url | select(startswith("https://"))' work/status.json) &&
   curl --silent --show-error --fail --location --proto '=https' --proto-redir '=https' \
     --max-time 180 --url "$VIDEO_URL" -o work/ai-intro.mp4
   ```

4. For comparison, run the Kling recipe as a separate paid request, then record actual elapsed seconds and billed cost in [comparison.csv](../examples/comparison.csv). Leave fields blank until measured.

References: [model discovery](https://docs.higgsfield.ai/docs/llms.txt), [request lifecycle](https://docs.higgsfield.ai/docs/concepts/requests.md), [polling](https://docs.higgsfield.ai/docs/concepts/polling.md), [billing and retention](https://docs.higgsfield.ai/docs/concepts/billing-and-retention.md).

Verification boundary: local MP4 rendering is tested separately. This provider recipe follows the documented API lifecycle; no paid Seedance or Kling request was run to validate account-specific payloads.
