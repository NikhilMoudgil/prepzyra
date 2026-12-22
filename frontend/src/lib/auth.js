
const API_URL = import.meta.env.VITE_API_URL;
const USE_MOCK = import.meta.env.VITE_AUTH_MOCK === "true";

const USERS_KEY = "prepzyra_mock_users";
const SESSION_KEY = "prepzyra_mock_session";

function createAuthError(code, message) {
  const error = new Error(message);
  error.code = code;
  return error;
}

// Read registered mock users
function getMockUsers() {
  try {
    return JSON.parse(localStorage.getItem(USERS_KEY)) || [];
  } catch {
    return [];
  }
}

// Save mock users
function saveMockUsers(users) {
  localStorage.setItem(USERS_KEY, JSON.stringify(users));
}

// Save session for both mock and real authentication
export function saveSession(data) {
  localStorage.setItem(
    SESSION_KEY,
    JSON.stringify({
      access_token: data.access_token,
      user: data.user,
    })
  );
}

// Get authentication token
export function getToken() {
  try {
    const session = JSON.parse(
      localStorage.getItem(SESSION_KEY)
    );
    return session?.access_token || null;
  } catch {
    return null;
  }
}

// Get logged-in user
export function getUser() {
  try {
    const session = JSON.parse(
      localStorage.getItem(SESSION_KEY)
    );
    return session?.user || null;
  } catch {
    return null;
  }
}

// Logout
export function clearSession() {
  localStorage.removeItem(SESSION_KEY);
}

// Mock registration
function mockRegister(payload) {
  const users = getMockUsers();
  const email = payload.email.trim().toLowerCase();

  const existingUser = users.find(
    (user) => user.email === email
  );

  if (existingUser) {
    throw createAuthError(
      "email_already_registered",
      "This email is already registered. Please log in."
    );
  }

  const newUser = {
    id: crypto.randomUUID(),
    name: payload.name.trim(),
    email,
    password: payload.password,
  };

  users.push(newUser);
  saveMockUsers(users);

  const { password, ...safeUser } = newUser;

  return {
    access_token: `mock-token-${newUser.id}`,
    token_type: "bearer",
    user: safeUser,
  };
}

// Mock login
function mockLogin(payload) {
  const users = getMockUsers();
  const email = payload.email.trim().toLowerCase();

  const existingUser = users.find(
    (user) => user.email === email
  );

  if (!existingUser) {
    throw createAuthError(
      "user_not_found",
      "Account not found. Please register first."
    );
  }

  if (existingUser.password !== payload.password) {
    throw createAuthError(
      "invalid_password",
      "Incorrect password. Please try again."
    );
  }

  const { password, ...safeUser } = existingUser;

  return {
    access_token: `mock-token-${existingUser.id}`,
    token_type: "bearer",
    user: safeUser,
  };
}

// Backend API request
async function apiRequest(endpoint, payload) {
  if (!API_URL) {
    throw createAuthError(
      "configuration_error",
      "API URL is not configured."
    );
  }

  let response;

  try {
    response = await fetch(
      `${API_URL.replace(/\/$/, "")}${endpoint}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      }
    );
  } catch {
    throw createAuthError(
      "network_error",
      "We can't reach the server. Check your connection and try again."
    );
  }

  const result = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = result.detail;
    const errorData =
      typeof detail === "object" && detail !== null
        ? detail
        : {};

    throw createAuthError(
      errorData.code || "unknown_error",
      errorData.message ||
        (typeof detail === "string" ? detail : null) ||
        "Something went wrong."
    );
  }

  return result;
}

// Register
export async function registerUser(payload) {
  if (USE_MOCK) {
    return mockRegister(payload);
  }

  return apiRequest("/api/v1/auth/register", payload);
}

// Login
export async function loginUser(payload) {
  if (USE_MOCK) {
    return mockLogin(payload);
  }

  return apiRequest("/api/v1/auth/login", payload);
}

// Google login
export async function googleLogin(credential) {
  return apiRequest("/api/v1/auth/google", {
    credential,
  });
}
