import streamlit as st
from io import BytesIO
import base64
from datetime import datetime
import json
import hashlib

# Optional QR code support
try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False

class AdvancedFeatures:
    """Advanced features for ScamShield AI"""
    
    @staticmethod
    def generate_qr_scanner():
        """QR Code scanner for phishing detection"""
        st.markdown("### 📱 QR Code Phishing Scanner")
        st.info("Upload a QR code image to check if it contains malicious links")
        
        uploaded_file = st.file_uploader("Upload QR Code", type=['png', 'jpg', 'jpeg'])
        
        if uploaded_file:
            try:
                from PIL import Image
                from pyzbar.pyzbar import decode
                
                image = Image.open(uploaded_file)
                decoded_objects = decode(image)
                
                if decoded_objects:
                    for obj in decoded_objects:
                        data = obj.data.decode('utf-8')
                        st.code(data)
                        return data
                else:
                    st.warning("No QR code detected in image")
            except ImportError:
                st.warning("⚠️ QR scanning requires: pip install pillow pyzbar")
            except Exception as e:
                st.error(f"Error scanning QR code: {e}")
        
        return None
    
    @staticmethod
    def threat_statistics(reports):
        """Generate threat statistics dashboard"""
        if not reports:
            return {
                'total_reports': 0,
                'today_reports': 0,
                'top_threats': []
            }
        
        today = datetime.now().date()
        today_count = sum(1 for r in reports if datetime.fromtimestamp(r['time']).date() == today)
        
        return {
            'total_reports': len(reports),
            'today_reports': today_count,
            'top_threats': reports[-5:]
        }
    
    @staticmethod
    def generate_report_hash(message):
        """Generate unique hash for scam report"""
        return hashlib.sha256(message.encode()).hexdigest()[:16]
    
    @staticmethod
    def export_report(message, risk_score, analysis):
        """Export detailed report as JSON"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'message': message,
            'risk_score': risk_score,
            'analysis': analysis,
            'report_id': AdvancedFeatures.generate_report_hash(message)
        }
        
        return json.dumps(report, indent=2)
