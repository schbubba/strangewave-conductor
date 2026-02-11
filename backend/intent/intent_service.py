import json
import time
from typing import Literal

from backend.core.log_exceptions import log_exceptions
from backend.api.api_context import ApiContext
from backend.base_service import BaseService
from backend.intent.training.data_encoder import DataEncoder
from backend.core.context_generator import ContextList, ContextGenerator

@log_exceptions
class IntentService(BaseService):
    def __init__(self, context: ApiContext, device=None, warmup=False):
        if context.enable_intent:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
        super().__init__(context)
        print(f"Model paths: {context.model_merged_path1}, {context.model_merged_path2}")
        self.warmup = warmup
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_path1 = context.model_merged_path1
        self.model_path2 = context.model_merged_path2
        self.current_model: Literal["action_model", "assistant_model"] = 'action_model'

    async def initialize(self):
        await super().initialize()

        self._load_model(self.current_model)


    def _load_model(self, model: Literal['action_model', 'assistant_model']):
        model_path = self.model_path1 if model == 'action_model' else self.model_path2
        self.logger.info(f"Loading model from {model_path} on {self.device}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            device_map="auto" if self.device == "cuda" else None,
            dtype=torch.float16 if self.device == "cuda" else torch.float32,
        )
        self.model.eval()
        
        # Try torch.compile (PyTorch 2.0+)
        if self.device == "cuda" and hasattr(torch, 'compile'):
            self.logger.info("Compiling model with torch.compile...")
            self.model = torch.compile(self.model, mode="reduce-overhead")

        if self.warmup:
            self._warmup()

    def _unload_model(self):
        if self.model:
            # Move model to CPU first
            self.model.cpu()
            
            # Delete all references
            del self.model
            self.model = None
            
            # Aggressive cleanup
            import gc
            gc.collect()
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()  # Wait for all operations to complete

    def load_model(self, model: Literal['action_model', 'assistant_model']):
        if not self.model or model != self.current_model:
            self._unload_model()
            self._load_model(model)
            self.current_model = model

    def _warmup(self):
        """Run a small prompt to warm up the model for faster first inference"""
        self.logger.info("Warming up model...")
        prompt = "Hello, this is a warmup prompt!"
        with torch.no_grad():
            tokens = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            _ = self.model.generate(**tokens, max_new_tokens=1)
        self.logger.info("Warm-up complete.")

    def predict_intent(self, 
                text, 
                max_new_tokens=128, 
                temperature=0.0) -> str:
        """
        Generate intent response for a given prompt.
        
        prompt : str : input text
        max_new_tokens : int : max tokens to generate
        temperature : float : randomness control
        """
        self.logger.info(f"User input: {text}")
        raw = self._predict(text, max_new_tokens, temperature)
        self.logger.info(f"Raw: {raw}")
        try:
            encoder = DataEncoder()
            result = encoder.decode_output(raw)
            print(f"Decoded: {result}")
            return result, raw
        except:
            return None, raw


    def _predict(self, 
                text, 
                max_new_tokens=128, 
                temperature=0.0) -> str:
        """
        Generate intent response for a given prompt.
        
        prompt : str : input text
        max_new_tokens : int : max tokens to generate
        temperature : float : randomness control
        """
        prompt = f"<s>[INST] Query: {text.strip()} [/INST]"

        self.logger.info(f"Prompt: {prompt}")
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id
            )

        decoded = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        if "[/INST]" in decoded:
            decoded = decoded.split("[/INST]", 1)[1]
        decoded = decoded.strip()
        decoded = (
            decoded
            .replace('Query:', '')
            .strip()
            .replace(text.strip(), '')
            .strip()
        )
        decoded = decoded.replace(text.strip(), '').strip()

        return decoded
