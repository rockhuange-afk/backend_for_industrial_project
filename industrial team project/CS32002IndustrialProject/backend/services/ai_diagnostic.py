from transformers import AutoProcessor, AutoModelForImageTextToText
import torch
import json

class AIDiagnosticService:
    _processor = None
    _model = None

    @classmethod
    def initialize(cls):
        if cls._model is None:
            cls._processor = AutoProcessor.from_pretrained("Qwen/Qwen3.5-0.8B")
            cls._model = AutoModelForImageTextToText.from_pretrained(
                "Qwen/Qwen3.5-0.8B",
                dtype=torch.bfloat16,
                device_map="auto"
            )

    @classmethod
    def generate_report(cls, data: dict) -> str:
        cls.initialize()
        data_json_str = json.dumps(data, indent=2)

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an ATM Time-Series Diagnostic Engine. "
                            "You will receive a sequence of telemetry snapshots over a time period. "
                            "Analyze trends, recurring errors, and correlations between metrics. "
                            "Strictly follow the format: \n"
                            "### 1. Trend Analysis\n"
                            "- [Describe patterns observed]\n"
                            "### 2. Probable Root Cause\n"
                            "- [Technical Reason]\n"
                            "### 3. Recommended Actions\n"
                            "1. [Action Step]"
                        )
                    }
                ]
            },
            # Few-shot example
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            '{\n'
                            '  "atm_id": "ATM-GB-0003",\n'
                            '  "timestamp": "2026-03-05T10:00:00.000Z",\n'
                            '  "atm_application_log": [\n'
                            '    {\n'
                            '      "log_level": "ERROR",\n'
                            '      "error_code": "ERR-0040",\n'
                            '      "error_detail": "IOException: Connection reset by peer."\n'
                            '    }\n'
                            '  ]\n'
                            '}'
                        )
                    }
                ]
            },
            {
                "role": "assistant",
                "content": [
                    {
                        "type": "text",
                        "text": '### 1. Probable Root Cause\n- Remote Host TCP Reset: The "Connection reset by peer" (ERR-0040) indicates the Terminal Handler (10.0.0.50) or an intermediate firewall forcibly closed the TCP session during the TLS handshake or active communication.\n### 2. Recommended Next Actions\n1. Verify Connectivity: Perform a telnet or Test-NetConnection to 10.0.0.50 on port 8443 from the ATM to confirm port availability.\n2. Check Server Logs: Review the Terminal Handler logs to identify why the remote end terminated the session.'
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": data_json_str
                    }
                ]
            }
        ]

        inputs = cls._processor.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(cls._model.device)

        outputs = cls._model.generate(
            **inputs,
            max_new_tokens=2048,
            temperature=0.2,
            do_sample=True,
            top_p=0.95,
        )

        return cls._processor.decode(outputs[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)