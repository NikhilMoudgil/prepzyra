import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { GoogleLogin } from "@react-oauth/google";

import {
  GraduationCap,
  Mail,
  Lock,
  User,
  Eye,
  EyeOff,
  ArrowRight,
  BookOpen,
  Brain,
  FileText,
} from "lucide-react";

import {
  getToken,
  getUser,
  saveSession,
  clearSession,
  registerUser,
  loginUser,
  googleLogin,
} from "../lib/auth";

import "./Auth.css";

function Auth() {
  const location = useLocation();
  const navigate = useNavigate();

  const isRegister = location.pathname === "/register";

  const nameRef = useRef(null);
  const emailRef = useRef(null);
  const passwordRef = useRef(null);
  const submittingRef = useRef(false);

  const [showPassword, setShowPassword] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [errors, setErrors] = useState({});

  const [user, setUser] = useState(null);

  // Redirect already logged-in users
  useEffect(() => {
    if (getToken()) {
      setUser(getUser());
      navigate("/dashboard", { replace: true });
    }
  }, [navigate]);

  // Clear form errors when switching between login/register
  useEffect(() => {
    setErrors({});
    setMessage("");
    setPassword("");
    setShowPassword(false);
  }, [location.pathname]);

  // Validate form before API request
  function validateForm() {
    const newErrors = {};

    const trimmedName = name.trim();
    const trimmedEmail = email.trim();

    if (isRegister && (!trimmedName || trimmedName.length > 100)) {
      newErrors.name = "Enter your full name.";
    }

    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!trimmedEmail || !emailPattern.test(trimmedEmail)) {
      newErrors.email = "Enter a valid email address.";
    }

    if (isRegister) {
      if (password.length < 8) {
        newErrors.password = "Use at least 8 characters.";
      } else if (password.length > 72) {
        newErrors.password = "Password must not exceed 72 characters.";
      }
    } else {
      if (!password) {
        newErrors.password = "Enter your password.";
      } else if (password.length > 72) {
        newErrors.password = "Password must not exceed 72 characters.";
      }
    }

    setErrors(newErrors);

    // Focus first invalid field
    if (newErrors.name) {
      nameRef.current?.focus();
    } else if (newErrors.email) {
      emailRef.current?.focus();
    } else if (newErrors.password) {
      passwordRef.current?.focus();
    }

    return Object.keys(newErrors).length === 0;
  }

  // Handle backend errors 

  function handleAuthError(error) {
    const code = error?.code;

    if (code === "user_not_found") {
      setMessage("Account not found. Please register first.");
    }
    else if (code === "invalid_password") {
      setMessage("Incorrect password. Please try again.");
      setPassword("");
    }
    else if (code === "email_already_registered") {
      setMessage("This email is already registered. Please log in.");
    }
    else if (code === "network_error") {
      setMessage(
        "We can't reach the server. Check your connection and try again."
      );
    }
    else {
      setMessage("Something went wrong. Please try again.");
    }
  }


  // Login and Register
  async function handleSubmit(e) {
    e.preventDefault();

    if (submittingRef.current) return;

    setMessage("");
    setErrors({});

    if (!validateForm()) return;

    submittingRef.current = true;
    setLoading(true);

    try {
      const payload = isRegister
        ? {
          name: name.trim(),
          email: email.trim(),
          password,
        }
        : {
          email: email.trim(),
          password,
        };

      const response = isRegister
        ? await registerUser(payload)
        : await loginUser(payload);

      if (!response?.access_token || !response?.user) {
        throw new Error("Invalid authentication response.");
      }

      saveSession(response);
      setUser(response.user);

      navigate("/dashboard", { replace: true });
    } catch (error) {
      handleAuthError(error);
    } finally {
      submittingRef.current = false;
      setLoading(false);
    }
  }

  // Handle Google authentication
  async function handleGoogleSuccess(credentialResponse) {
    if (!credentialResponse.credential) {
      setMessage("Google sign-in failed. Please try again.");
      return;
    }

    if (submittingRef.current) return;

    submittingRef.current = true;
    setLoading(true);
    setMessage("");

    try {
      const response = await googleLogin(
        credentialResponse.credential
      );

      if (!response?.access_token || !response?.user) {
        throw new Error("Invalid authentication response.");
      }

      saveSession(response);
      setUser(response.user);

      navigate("/dashboard", { replace: true });
    } catch (error) {
      handleAuthError(error);
    } finally {
      submittingRef.current = false;
      setLoading(false);
    }
  }

  // Logout
  function handleLogout() {
    clearSession();
    setUser(null);
    setName("");
    setEmail("");
    setPassword("");
    setMessage("");
    navigate("/login", { replace: true });
  }




  return (
    <div className="auth-page">

      {/* Left section */}
      <div className="auth-left">

        <Link to="/" className="auth-logo">
          <GraduationCap size={30} />
          <span>Prepzyra</span>
        </Link>

        <div className="auth-message">
          <span className="auth-tag">
            YOUR SEMESTER, SMARTER
          </span>

          <h1>
            Prepare Smarter.
            <span> Achieve More.</span>
          </h1>

          <p>
            Your personal AI academic assistant to understand
            concepts, analyze question papers and prepare
            confidently for examinations.
          </p>

          <div className="auth-benefits">
            <div>
              <Brain />
              <span>AI-powered academic assistance</span>
            </div>

            <div>
              <FileText />
              <span>Smart previous year paper analysis</span>
            </div>

            <div>
              <BookOpen />
              <span>Personalized learning experience</span>
            </div>
          </div>
        </div>

        <div className="auth-bottom-text">
          © 2026 Prepzyra. All rights reserved.
        </div>
      </div>

      {/* Right section */}
      <div className="auth-right">
        <div className="auth-card">

          <div className="auth-mobile-logo">
            <GraduationCap size={28} />
            <span>Prepzyra</span>
          </div>

          <div className="auth-heading">
            <h2>
              {isRegister
                ? "Create Your Account"
                : "Welcome Back!"}
            </h2>

            <p>
              {isRegister
                ? "Start your smarter academic journey today."
                : "Login to continue your learning journey."}
            </p>
          </div>

          {user ? (
            <div className="auth-logged-in">
              <h3>Welcome!</h3>
              <p>{user.name || user.email}</p>
              <p>{user.email}</p>

              <button
                type="button"
                className="auth-submit"
                onClick={handleLogout}
              >
                Logout
              </button>
            </div>
          ) : (
            <>
              <form onSubmit={handleSubmit} noValidate>

                {/* Full name */}
                {isRegister && (
                  <div className="form-group">
                    <label htmlFor="name">Full Name</label>

                    <div className="input-wrapper">
                      <User size={18} />

                      <input
                        ref={nameRef}
                        id="name"
                        type="text"
                        placeholder="Enter your full name"
                        value={name}
                        onChange={(e) => {
                          setName(e.target.value);
                          setErrors((prev) => ({
                            ...prev,
                            name: "",
                          }));
                        }}
                        autoComplete="name"
                        maxLength={100}
                      />
                    </div>

                    {errors.name && (
                      <p className="field-error">{errors.name}</p>
                    )}
                  </div>
                )}

                {/* Email */}
                <div className="form-group">
                  <label htmlFor="email">Email Address</label>

                  <div className="input-wrapper">
                    <Mail size={18} />

                    <input
                      ref={emailRef}
                      id="email"
                      type="email"
                      placeholder="Enter your email"
                      value={email}
                      onChange={(e) => {
                        setEmail(e.target.value);
                        setErrors((prev) => ({
                          ...prev,
                          email: "",
                        }));
                      }}
                      autoComplete="email"
                    />
                  </div>

                  {errors.email && (
                    <p className="field-error">{errors.email}</p>
                  )}
                </div>

                {/* Password */}
                <div className="form-group">
                  <label htmlFor="password">Password</label>

                  <div className="input-wrapper">
                    <Lock size={18} />

                    <input
                      ref={passwordRef}
                      id="password"
                      type={showPassword ? "text" : "password"}
                      placeholder="Enter your password"
                      value={password}
                      onChange={(e) => {
                        setPassword(e.target.value);
                        setErrors((prev) => ({
                          ...prev,
                          password: "",
                        }));
                      }}
                      maxLength={72}
                      autoComplete={
                        isRegister
                          ? "new-password"
                          : "current-password"
                      }
                    />

                    <button
                      type="button"
                      className="password-toggle"
                      onClick={() =>
                        setShowPassword((prev) => !prev)
                      }
                      aria-label={
                        showPassword
                          ? "Hide password"
                          : "Show password"
                      }
                    >
                      {showPassword
                        ? <EyeOff size={18} />
                        : <Eye size={18} />}
                    </button>
                  </div>

                  {errors.password && (
                    <p className="field-error">{errors.password}</p>
                  )}
                </div>

                {/* Forgot password */}
                {!isRegister && (
                  <div className="forgot-password">
                    <a href="mailto:?subject=Password%20reset%20request">
                      Forgot password?
                    </a>
                  </div>
                )}

                {/* Error message */}
                {message && (
                  <div
                    className="auth-message-box error"
                    role="alert"
                  >
                    {message}
                  </div>
                )}

                {/* Submit */}
                <button
                  type="submit"
                  className="auth-submit"
                  disabled={loading}
                >
                  {loading
                    ? "Please wait..."
                    : isRegister
                      ? "Create Account"
                      : "Login"}

                  {!loading && <ArrowRight size={18} />}
                </button>
              </form>

              <div className="auth-divider">
                <span>or</span>
              </div>

              <div className="google-login-container">
                <GoogleLogin
                  onSuccess={handleGoogleSuccess}
                  onError={() => {
                    setMessage("Google sign-in failed. Please try again.");
                  }}
                  text="continue_with"
                  shape="rectangular"
                  width="650"
                />
              </div>

              <div className="auth-switch">
                {isRegister
                  ? "Already have an account?"
                  : "Don't have an account?"}

                {isRegister ? (
                  <Link to="/login"> Login</Link>
                ) : (
                  <Link to="/register"> Register</Link>
                )}
              </div>
            </>
          )}

        </div>
      </div>
    </div>
  );
}

export default Auth;
