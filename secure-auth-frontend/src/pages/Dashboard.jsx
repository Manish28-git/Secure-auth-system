import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function Dashboard() {
  const [mfaEnabled, setMfaEnabled] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchMfaStatus = async () => {
      try {
        const res = await api.get("/mfa/status");
        setMfaEnabled(res.data.mfa_enabled);
      } catch (err) {
        console.error(err);
      }
    };

    fetchMfaStatus();
  }, []);

  const logout = () => {
    localStorage.clear();
    navigate("/login");
  };

  return (
    <div className="glass-card">
      <h2>Dashboard</h2>

      <p className="glass-text">
        Welcome! You are logged in securely 🔐
      </p>

      {mfaEnabled === false && (
        <button
          className="glass-btn"
          style={{ marginTop: 10 }}
          onClick={() => navigate("/mfa-enroll")}
        >
          Enable MFA
        </button>
      )}

      {mfaEnabled === true && (
        <p className="success" style={{ marginTop: 10 }}>
          MFA is enabled on your account ✅
        </p>
      )}

      <button
        className="glass-btn"
        style={{ marginTop: 15 }}
        onClick={logout}
      >
        Logout
      </button>
    </div>
  );
}
