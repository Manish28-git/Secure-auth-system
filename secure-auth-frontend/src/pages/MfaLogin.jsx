import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import api from "../services/api";

export default function MfaLogin() {
  const [otp, setOtp] = useState("");
  const navigate = useNavigate();
  const location = useLocation();

  const userId = location.state?.userId;

  const verifyMfaLogin = async () => {
    try {
      const res = await api.post("/mfa/verify-login", {
        user_id: userId,
        code: otp,
      });

      localStorage.setItem("access_token", res.data.access_token);
      localStorage.setItem("refresh_token", res.data.refresh_token);

      navigate("/dashboard");
    } catch {
      alert("Invalid OTP");
    }
  };

  return (
    <div className="glass-card">
      <h2>MFA Verification</h2>

      <input
        className="glass-input"
        placeholder="Enter 6-digit OTP"
        value={otp}
        onChange={(e) =>
          setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))
        }
      />

      <button className="glass-btn" onClick={verifyMfaLogin}>
        Verify & Login
      </button>
    </div>
  );
}
