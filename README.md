# Dictabar offline models

Download individual files from [Releases](https://github.com/k3xpl0r/dictabar-models/releases). Each manifest records original download locations, byte counts and SHA-256 checksums. The publisher verifies the source files and GitHub's uploaded copies before making a release public.

## Translation

Firefox Translations models © Mozilla and contributors, mirrored unchanged from [Dictate Keyboard](https://github.com/DevEmperor/DictateKeyboard/releases/tag/translation-models-v1). See the [Mozilla Public License 2.0](licenses/MPL-2.0.txt), [notices](licenses/NOTICE.txt) and [training sources](https://github.com/mozilla/translations/tree/a6310e24669df32a9098faadccbb1206448b51cb).

## Speech and audio

[Speech manifest](speech-models-v1.json) lists the model identifier, author, source and checksum for each file. See [individual licenses](licenses/) and [Dictate Keyboard's model credits and conversion notes](licenses/Dictate-NOTICE.txt). Model metadata adapted from Dictate Keyboard © 2026 DevEmperor under [Apache 2.0](licenses/Apache-2.0.txt). Each model retains its own terms.

- NVIDIA, primeline, Moondream and FluidVoice speech weights use [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Dictabar Voice converts FluidVoice's Parakeet Pico 1.1.0 (derived from NVIDIA Parakeet via [Moondream Ultra](https://huggingface.co/moondream/parakeet-ultra)) to ONNX and repacks the quantized weights.
- [Banafo Kroko](https://huggingface.co/Banafo/Kroko-ASR) community models use [Attribution-ShareAlike](https://creativecommons.org/licenses/by-sa/4.0/).
- [TinyASR English](https://huggingface.co/JustACluelessKidAtSchool/TinyASR-en-sherpa-onnx) by JustACluelessKidAtSchool uses the [GNU General Public License v3](licenses/TinyASR-GPL.txt). The [conversion source](https://huggingface.co/JustACluelessKidAtSchool/TinyASR-en-sherpa-onnx/blob/main/export_sherpa_onnx.py) uses [Telegram's checkpoint](https://huggingface.co/TelegramMessenger/TinyASR/tree/7a22af6ecb5b28aab96afb92be6b528b079a4d7d/checkpoints/float32/en-ru-uk).
- [SraVaani](https://huggingface.co/ARTPARK-IISc/SraVaani-1.5) by ARTPARK-IISc uses [SumanthBolle's conversion](https://huggingface.co/SumanthBolle/SraVaani-1.5-sherpa-onnx-int8) repacked as a single file. See [MIT license](licenses/SraVaani-1.5.txt).
- [GTCRN](https://github.com/Xiaobin-Rong/gtcrn) uses the [MIT license](licenses/GTCRN.txt). [SenseVoice Small](https://github.com/FunAudioLLM/SenseVoice) by Alibaba Group uses the [FunASR model license](licenses/FunASR.txt).

## Publishing a new version

Add a manifest named `<family>-models-v<number>.json` on the main branch with its license notices. Each filename must be unique within the release. List source URLs in concatenation order and specify the byte count and SHA-256 digest of the complete file.

GitHub Actions downloads the files, checks them, and stages them in a draft. It publishes only when every uploaded file matches the manifest. To resume a failed upload, run **Publish verified models** again. Published versions stay unchanged. Update the app catalog after verifying the public release.
