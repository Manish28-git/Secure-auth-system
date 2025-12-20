import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();

    const res = await api.post("/auth/login", { email, password });

    if (res.data.mfa_required) {
      navigate("/mfa-login", { state: { userId: res.data.user_id } });
      return;
    }

    localStorage.setItem("access_token", res.data.access_token);
    localStorage.setItem("refresh_token", res.data.refresh_token);
    navigate("/dashboard");
  };

  return (
    <div className="glass-card">
      <h2>Login</h2>

      <form onSubmit={handleLogin}>
        <input
          className="glass-input"
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          className="glass-input"
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button className="glass-btn">Login</button>
      </form>
    </div>
  );
}
