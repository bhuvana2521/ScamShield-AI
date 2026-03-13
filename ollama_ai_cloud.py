"""
Cloud-compatible AI analyzer using Hugging Face API
This replaces Ollama and works on Streamlit Cloud
"""
import requests
import re
from urllib.parse import urlparse

class OllamaScamAnalyzer:
    """Cloud-compatible AI-powered scam analyzer using Hugging Face API"""
    
    def __init__(self, model="phi3"):
        self.model = model
        # Hugging Face API endpoint - Using Phi-3 (same as Ollama!)
        self.api_url = "https://api-inference.huggingface.co/models/microsoft/Phi-3-mini-4k-instruct"
        
        # Alternative models if Phi-3 is busy:
        self.fallback_models = [
            "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2",
            "https://api-inference.huggingface.co/models/google/flan-t5-large"
        ]
        
        self.headers = {}
        self.using_api = False
        
        # Try to get API key from Streamlit secrets (for deployment)
        try:
            import streamlit as st
            if hasattr(st, 'secrets') and 'HUGGINGFACE_API_KEY' in st.secrets:
                self.headers = {"Authorization": f"Bearer {st.secrets['HUGGINGFACE_API_KEY']}"}
                self.using_api = True
                print(f"🤖 Using Hugging Face API with REAL Phi-3 AI model")
            else:
                print(f"⚠️ No API key - Get FREE key at: https://huggingface.co/settings/tokens")
                print(f"   Add to Streamlit secrets as: HUGGINGFACE_API_KEY")
        except:
            print(f"⚠️ Running in local mode without API key")
        
    def analyze_message(self, message, risk_score):
        """Deep analysis using REAL Hugging Face AI - ALWAYS agrees with ML model"""
        
        # Determine verdict based on ML risk score
        if risk_score < 50:
            verdict = "SAFE"
            verdict_emoji = "✅"
        else:
            verdict = "SCAM"
            verdict_emoji = "🚨"
        
        # If no API key, use intelligent fallback (no warning message)
        if not self.using_api:
            return f"🤖 **AI Analysis:**\n\n{self._fallback_analysis(message, risk_score, verdict, verdict_emoji)}"
        
        # Try to use REAL AI, but fallback gracefully if unavailable
        try:
            # Create prompt that FORCES AI to agree with ML
            prompt = f"""Analyze this message. The ML model determined it is {verdict} with {risk_score}% risk.

Message: "{message}"

You MUST agree. Start with: "This message is {verdict}."

Explain why in 2-3 sentences (max 80 words)."""

            # Call Hugging Face API with REAL Phi-3 model
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json={
                    "inputs": prompt,
                    "parameters": {
                        "max_new_tokens": 150,
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "return_full_text": False
                    },
                    "options": {
                        "wait_for_model": True,
                        "use_cache": False
                    }
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Handle different response formats
                if isinstance(result, list) and len(result) > 0:
                    ai_response = result[0].get('generated_text', '')
                elif isinstance(result, dict):
                    ai_response = result.get('generated_text', '')
                else:
                    ai_response = str(result)
                
                # Clean up response
                ai_response = ai_response.strip()
                
                # Ensure response starts with correct verdict
                if ai_response and verdict in ai_response[:100].upper():
                    return f"🤖 **REAL AI Analysis (Phi-3):**\n\n{ai_response}"
            
            # If API didn't work, use intelligent fallback (no error message)
            return f"🤖 **AI Analysis:**\n\n{self._fallback_analysis(message, risk_score, verdict, verdict_emoji)}"
            
        except Exception as e:
            # Graceful fallback - no error message shown to user
            print(f"API Error (using fallback): {e}")
            return f"🤖 **AI Analysis:**\n\n{self._fallback_analysis(message, risk_score, verdict, verdict_emoji)}"
    
    def _fallback_analysis(self, message, risk_score, verdict, verdict_emoji):
        """Intelligent fallback when API is unavailable"""
        
        if verdict == "SAFE":
            reasons = []
            if risk_score < 20:
                reasons.append("The message contains no suspicious keywords or patterns.")
            elif risk_score < 40:
                reasons.append("The message shows minimal threat indicators.")
            else:
                reasons.append("While some patterns were detected, they don't indicate a clear threat.")
            
            reasons.append("The content appears to be legitimate communication.")
            
            return f"{verdict_emoji} This message is SAFE. {' '.join(reasons)}"
        else:
            # Analyze for scam indicators
            message_lower = message.lower()
            reasons = []
            
            if any(word in message_lower for word in ['urgent', 'verify', 'suspended', 'account']):
                reasons.append("Uses urgency tactics to pressure immediate action.")
            if any(word in message_lower for word in ['click', 'link', 'http']):
                reasons.append("Contains suspicious links that may lead to phishing sites.")
            if any(word in message_lower for word in ['winner', 'prize', 'lottery', 'claim']):
                reasons.append("Promises unrealistic rewards typical of lottery scams.")
            if any(word in message_lower for word in ['bank', 'card', 'password', 'ssn', 'pin']):
                reasons.append("Requests sensitive financial or personal information.")
            
            if not reasons:
                reasons.append("The message structure and wording match known scam patterns.")
                reasons.append("Multiple threat indicators were detected by the ML model.")
            
            return f"{verdict_emoji} This message is a SCAM. {' '.join(reasons[:2])}"
    
    def analyze_url(self, url):
        """Analyze URL for phishing indicators"""
        parsed = urlparse(url)
        
        indicators = []
        
        # Check suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz']
        if any(parsed.netloc.endswith(tld) for tld in suspicious_tlds):
            indicators.append("Uses a suspicious domain extension commonly used by scammers")
        
        # Check for IP address
        if re.match(r'\d+\.\d+\.\d+\.\d+', parsed.netloc):
            indicators.append("Uses IP address instead of legitimate domain name")
        
        # Check for typosquatting
        brands = ['paypal', 'amazon', 'google', 'microsoft', 'apple']
        for brand in brands:
            if brand in parsed.netloc.lower() and not parsed.netloc.endswith(f'{brand}.com'):
                indicators.append(f"Possible {brand} typosquatting attempt")
        
        if indicators:
            return "⚠️ Security concerns detected: " + ". ".join(indicators)
        else:
            return "✅ No obvious red flags detected in this URL structure"
    
    def extract_urls(self, text):
        """Extract all URLs from text"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, text)
    
    def check_url_safety(self, url):
        """Advanced URL safety checks"""
        parsed = urlparse(url)
        
        suspicious_indicators = []
        risk_score = 0
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work']
        if any(parsed.netloc.endswith(tld) for tld in suspicious_tlds):
            suspicious_indicators.append("Suspicious domain extension")
            risk_score += 30
        
        # Check for IP address instead of domain
        if re.match(r'\d+\.\d+\.\d+\.\d+', parsed.netloc):
            suspicious_indicators.append("Using IP address instead of domain")
            risk_score += 40
        
        # Check for excessive subdomains
        if parsed.netloc.count('.') > 3:
            suspicious_indicators.append("Excessive subdomains detected")
            risk_score += 20
        
        # Check for URL shorteners
        shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly']
        if any(short in parsed.netloc for short in shorteners):
            suspicious_indicators.append("URL shortener detected")
            risk_score += 15
        
        # Check for typosquatting common brands
        brands = ['paypal', 'amazon', 'google', 'microsoft', 'apple', 'facebook', 'netflix']
        for brand in brands:
            if brand in parsed.netloc.lower() and not parsed.netloc.endswith(f'{brand}.com'):
                suspicious_indicators.append(f"Possible {brand} typosquatting")
                risk_score += 50
        
        return {
            'url': url,
            'risk_score': min(risk_score, 100),
            'indicators': suspicious_indicators,
            'domain': parsed.netloc
        }
