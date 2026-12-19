# Cormak AI Video Generation Toolkit

Test a product pitch with a short MP4 before paying for a full shoot. This official Cormak client brings the [AI Video Generator](https://app.cormak.app/video) into a Docker workflow. Use Text to Video to block out a scene or Image to Video to anchor a shot to a product photograph.

[Recover a job after its container exits](https://cormak-group.gitlab.io/recovery/) in the Cormak API field guide.

## Docker AI Video Generation for a product launch

For a coffee shop, start with a slow push toward a cup at sunrise. Review steam, camera motion and the shape of the cup. For a second shot, mount a real photograph and keep the movement subtle. Check lettering frame by frame before publishing. You can use the finished clip on a landing page built in Cormak.

## FAQ

### Is Cormak an Affordable AI Video Generator?

A live Cormak API quote on 19 December 2026 returned **7 AI credits** for four seconds of Veo 3.1 Lite at 720p without audio from text. Three shots at that rate use 21 credits before retakes. Check your own quote before submitting. The video SDK checks the ceiling immediately before submission, but the server does not lock the quote.

### When is Cormak a good Higgsfield Alternative?

If you already use Cormak for a website or product visuals, you can spend available credits on short clips without adding another video subscription. Compare the [Cormak plan and example costs](https://cormak.app/vs/higgsfield) with [Higgsfield pricing](https://higgsfield.ai/pricing) for the same model, length, audio and resolution. Credits have different values across services. A frequent creator with an unlimited offer may reach a different conclusion.

### Can I use it for AI Filmmaking?

Yes, shot by shot. Write a shot list, reuse a reference image for continuity, and save each MP4 separately. Assemble the sequence in your editing software. Use `models` to inspect available options and `generate --help` for duration, audio and resolution flags.

## How do I run the toolkit?

1. [Register at Cormak](https://app.cormak.app/?lang=en) with Sign up and verify your email. Developer API access requires Pro, Business or Elite. Review AI processing consent in [Settings](https://app.cormak.app/settings).
2. [Create an API key](https://app.cormak.app/api). Set CORMAK_API_KEY in your shell using a secret manager. Never bake it into the image. Anyone with Docker administrator access may inspect container environments.
3. Run these commands in Bash on Linux or macOS with Docker. The client runs on AMD64 and ARM64. Cormak processes prompts and images remotely over HTTPS. No local GPU is required.

```bash
image=ecab111/cormak-video:1.0.1
docker pull "$image"
mkdir -p results inputs
tool() {
  docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges \
    --user "$(id -u):$(id -g)" -e CORMAK_API_KEY \
    -v "$PWD/results:/out" -v "$PWD/inputs:/in:ro" "$image" "$@"
}
tool account
prompt="Slow push toward a coffee cup at sunrise"
tool quote --prompt "$prompt"
# This command spends credits if accepted
tool generate --prompt "$prompt" --max-credits 7
```

Copy the returned job ID into the next commands. The request UUID printed to stderr is for retries only. If submission times out, reuse the same options and `--request-id UUID` to avoid an accidental second job.

```bash
job="REPLACE_WITH_JOB_ID"
tool status "$job"
tool save "$job" /out/product.mp4
```

The file appears in `results`. Save polls for up to 900 seconds and refuses to overwrite a file. If it times out, repeat save with the same job ID. The cloud job continues. For HTTP 401 check the key. For 429 wait before retrying.

### How do I use a local image?

Put a PNG, JPEG or WebP up to 2,250,000 bytes in inputs. Use only assets you have permission to process.

```bash
tool quote --image /in/product.jpgmp4RA
# Adjust the ceiling after checking the quote
tool generate --image /in/product.jpgmp4RA --max-credits 7
```

## Source and documentation

[Launch a business with Cormak](https://cormak.app/) · [API reference](https://cormak.app/api/docs) · [Video Studio](https://app.cormak.app/video) · [3D generator and editor](https://app.cormak.app/3d) · [Video Docker source](https://github.com/ecabpro-sudo/cormak-video-docker) · [3D Docker source](https://github.com/ecabpro-sudo/cormak-3d-docker) · [Python SDK](https://github.com/ecabpro-sudo/cormak-video)

Build locally with `docker build -t toolkit .` and inspect commands with `docker run --rm toolkit --help`. GitHub Actions tests both architectures on pushes. Maintainers publish with a version tag such as v1.0.1 after configuring DOCKERHUB_TOKEN.
