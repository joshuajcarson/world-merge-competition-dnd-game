"""Thin wrapper over Forge's Automatic1111-compatible REST API.

Forge must be running locally with the API enabled: launch it with `--api`
(see README.md). Without that flag every /sdapi route returns 404.
"""
import base64
import json

import requests


class ForgeClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def health_check(self):
        """Raises if Forge isn't reachable with the API enabled. Returns Forge's current options.

        Deliberately not /sdapi/v1/sd-models: on current Forge builds that endpoint
        returns HTTP 500 whenever an SDXL checkpoint is present (a response-validation
        bug in Forge itself), even though generation works fine.
        """
        r = requests.get(f"{self.base_url}/sdapi/v1/options", timeout=5)
        r.raise_for_status()
        return r.json()

    def set_checkpoint(self, checkpoint_name):
        if not checkpoint_name or checkpoint_name.startswith("REPLACE_WITH"):
            raise ValueError(
                "No checkpoint configured — edit tools/image-gen/config.yaml "
                "and set the real SDXL checkpoint filename Forge has loaded."
            )
        r = requests.post(
            f"{self.base_url}/sdapi/v1/options",
            json={"sd_model_checkpoint": checkpoint_name},
            timeout=60,
        )
        r.raise_for_status()

    def txt2img(
        self,
        prompt,
        negative_prompt="",
        width=1024,
        height=1024,
        steps=30,
        cfg_scale=7,
        sampler_name="DPM++ 2M Karras",
        seed=-1,
        count=1,
    ):
        """Returns [(png_bytes, seed), ...], one per image.

        count > 1 runs that many sequential generations (n_iter, batch_size 1) so an
        8GB card never has to hold several images in memory at once. Each image gets
        its own seed, reported by Forge, so any one of them can be reproduced.
        """
        payload = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "width": width,
            "height": height,
            "steps": steps,
            "cfg_scale": cfg_scale,
            "sampler_name": sampler_name,
            "seed": seed,
            "n_iter": count,
            "batch_size": 1,
        }
        r = requests.post(f"{self.base_url}/sdapi/v1/txt2img", json=payload, timeout=1200)
        r.raise_for_status()
        data = r.json()
        images = [base64.b64decode(img) for img in data["images"]]
        try:
            seeds = json.loads(data["info"])["all_seeds"]
        except (KeyError, ValueError, TypeError):
            seeds = []
        if len(seeds) < len(images):  # Forge didn't report them; fall back to base+offset
            base = seed if seed >= 0 else 0
            seeds = [base + i for i in range(len(images))]
        return list(zip(images, seeds))

    def img2img(self, init_image, prompt, denoising_strength=0.65, pose_image=None,
                pose_model="controlnet_openpose_sdxl_xinsir [d0333a45]", pose_weight=0.8,
                count=1, seed=-1, **kw):
        """Repaint a base image (raw PNG bytes) from the prompt. Returns [(png_bytes, seed), ...].

        denoising_strength: how much Forge may change the base. About 0.55-0.7 keeps the
        layout and props of a rough sketch while replacing its flat shapes with detail.
        pose_image: an OpenPose skeleton PNG (already a skeleton, so no preprocessor) that
        locks the body pose through the ControlNet.
        Other keywords (negative_prompt, width, height, steps, cfg_scale, sampler_name) go
        to Forge as in txt2img.
        """
        payload = dict(kw, prompt=prompt, init_images=[base64.b64encode(init_image).decode()],
                       denoising_strength=denoising_strength, seed=seed, n_iter=count, batch_size=1)
        if pose_image is not None:
            payload["alwayson_scripts"] = {"ControlNet": {"args": [{
                "enabled": True, "image": base64.b64encode(pose_image).decode(),
                "module": "None", "model": pose_model, "weight": pose_weight,
                "resize_mode": "Crop and Resize", "control_mode": "Balanced",
            }]}}
        r = requests.post(f"{self.base_url}/sdapi/v1/img2img", json=payload, timeout=1200)
        r.raise_for_status()
        data = r.json()
        images = [base64.b64decode(img) for img in data["images"]][:count]  # ControlNet appends its map
        try:
            seeds = json.loads(data["info"])["all_seeds"]
        except (KeyError, ValueError, TypeError):
            seeds = []
        if len(seeds) < len(images):
            base = seed if seed >= 0 else 0
            seeds = [base + i for i in range(len(images))]
        return list(zip(images, seeds))

    def upscale(self, image_bytes, upscaler_1="4x-UltraSharp", target_width=1400, target_height=1050):
        """Runs an image through Forge's extras upscaler. Returns raw PNG bytes."""
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        payload = {
            "image": encoded,
            "upscaler_1": upscaler_1,
            "resize_mode": 1,
            "upscaling_resize_w": target_width,
            "upscaling_resize_h": target_height,
            "upscaling_crop": False,
        }
        r = requests.post(f"{self.base_url}/sdapi/v1/extra-single-image", json=payload, timeout=1200)
        r.raise_for_status()
        return base64.b64decode(r.json()["image"])


def build_lora_tag(lora_config):
    """lora_config is the {name, weight, ...} dict from config.yaml, or None."""
    if not lora_config:
        return ""
    name = lora_config["name"]
    if name.startswith("REPLACE_WITH"):
        raise ValueError(
            "No LoRA configured — edit tools/image-gen/config.yaml and set "
            "the real LoRA filename you downloaded into Forge's models/Lora folder."
        )
    weight = lora_config.get("weight", 0.8)
    return f" <lora:{name}:{weight}>"
