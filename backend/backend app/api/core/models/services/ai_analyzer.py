import google.generativeai as genai
import json
import os
from typing import Dict

class ShadowAI:
    """
    Google Gemini Powered Analysis - Free/Cheap alternative to OpenAI
    """
    
    def __init__(self):
        # Gemini configure karo
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel('gemini-pro')
    
    def analyze_recon(self, recon_data: dict, target: str) -> Dict:
        """
        Gemini se security analysis lo - Yeh $49/month mein bikk sakta hai
        """
        prompt = f"""
        You are a senior cybersecurity analyst with 10+ years experience.
        Analyze this reconnaissance data and provide a professional security assessment.
        
        TARGET: {target}
        TYPE: {recon_data.get('type', 'unknown')}
        OPEN PORTS: {recon_data.get('ports', [])}
        TECHNOLOGIES DETECTED: {recon_data.get('technologies', [])}
        SHODAN DATA: {recon_data.get('shodan', {})}
        
        Provide a JSON response with this exact structure:
        {{
            "executive_summary": "2-3 sentences explaining the risk to non-technical CEO/CFO",
            "risk_level": "CRITICAL" or "HIGH" or "MEDIUM" or "LOW",
            "shadow_score": number between 0-1000,
            "key_findings": ["list of 3-5 specific technical findings"],
            "recommendations": ["priority action items"],
            "false_positive": false,
            "compliance_concerns": ["GDPR, SOC2, ISO27001 issues if any"],
            "business_impact": "potential financial/reputational damage in 1 sentence"
        }}
        
        Rules for shadow_score:
        - CRITICAL (750-1000): Ransomware risk, exposed databases, admin panels, port 3389/22 open
        - HIGH (500-749): Unusual ports, outdated software, exposed services
        - MEDIUM (250-499): Standard web services, minor info disclosure
        - LOW (0-249): Minimal exposure, standard security posture
        
        Return ONLY valid JSON, no markdown, no explanations outside JSON.
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    max_output_tokens=2000
                )
            )
            
            # Agar response text mein hai, usse JSON mein convert karo
            result_text = response.text
            
            # Sometimes Gemini wraps in ```json ... ``` markdown, clean it
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            
            # Ensure required fields
            if 'shadow_score' not in result:
                result['shadow_score'] = 500
            if 'risk_level' not in result:
                result['risk_level'] = 'MEDIUM'
            
            return result
            
        except Exception as e:
            print(f"Gemini Error: {e}")
            # Fallback response
            return {
                "executive_summary": f"Security analysis for {target} indicates exposure requiring review.",
                "risk_level": "MEDIUM",
                "shadow_score": 550,
                "key_findings": ["Analysis completed with basic metrics", "Standard port configuration detected"],
                "recommendations": ["Review open ports", "Verify firewall rules"],
                "false_positive": False,
                "compliance_concerns": [],
                "business_impact": "Moderate exposure level requires standard hardening procedures.",
                "error": str(e)
            }
    
    def compare_scans(self, current: Dict, previous: Dict) -> Dict:
        """Diff checking using Gemini"""
        prompt = f"""
        Compare these two security scans and identify changes:
        
        PREVIOUS SCAN:
        - Date: {previous.get('date', 'unknown')}
        - Score: {previous.get('shadow_score', 0)}
        - Ports: {previous.get('ports', [])}
        - Services: {previous.get('technologies', [])}
        
        CURRENT SCAN:
        - Score: {current.get('shadow_score', 0)}
        - Ports: {current.get('ports', [])}
        - Services: {current.get('technologies', [])}
        
        Identify security changes and return JSON:
        {{
            "alert_severity": "CRITICAL" or "HIGH" or "MEDIUM" or "LOW",
            "new_ports": [],
            "closed_ports": [],
            "service_changes": [],
            "summary": "What changed and why it matters in 1 sentence",
            "immediate_action_required": true or false
        }}
        
        Rules:
        - CRITICAL: New ports > 2, or admin ports (22, 3389) newly opened
        - HIGH: Score increase > 100, suspicious services detected
        - LOW: Minor changes, ports closed (improvement)
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            return json.loads(result_text)
        except:
            # Simple fallback
            curr_ports = set(current.get('ports', []))
            prev_ports = set(previous.get('ports', []))
            new_ports = list(curr_ports - prev_ports)
            
            severity = "CRITICAL" if len(new_ports) > 2 else "HIGH" if len(new_ports) > 0 else "LOW"
            
            return {
                "alert_severity": severity,
                "new_ports": new_ports,
                "closed_ports": list(prev_ports - curr_ports),
                "service_changes": [],
                "summary": f"Detected {len(new_ports)} new exposed ports since last scan",
                "immediate_action_required": len(new_ports) > 0
            }