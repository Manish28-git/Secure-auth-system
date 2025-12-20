import { useState } from "react";
import api from "../services/api";

export default function MfaEnroll() {
  const [qr, setQr] = useState(null);
  const [secret, setSecret] = useState(null);
  const [otp, setOtp] = useState("");
  const [verified, setVerified] = useState(false);

  const generateQr = async () => {
    const res = await api.post("/mfa/enroll");
    setQr(res.data.qr_code);
    setSecret(res.data.secret);
  };

  const verifyOtp = async () => {
    try {
      await api.post("/mfa/verify", { code: otp });
      setVerified(true);
    } catch {
      alert("Invalid OTP");
    }
  };

  return (
    <div className="glass-card">
      <h2>MFA Enrollment</h2>

      {!qr && (
        <button className="glass-btn" onClick={generateQr}>
          Generate QR Code
        </button>
      )}

      {qr && !verified && (
        <>
          <img
            className="qr-img"
            src={`data:image/png;base64,${qr}`}
            alt="MFA QR"
          />

          <p className="glass-text">
            Manual Secret: <strong>{secret}</strong>
          </p>

          <input
            className="glass-input"
            placeholder="Enter 6-digit OTP"
            value={otp}
            onChange={(e) =>
              setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))
            }
          />

          <button className="glass-btn" onClick={verifyOtp}>
            Verify OTP
          </button>
        </>
      )}

      {verified && (
        <p className="success">MFA Enabled Successfully ✅</p>
      )}
    </div>
  );
}
