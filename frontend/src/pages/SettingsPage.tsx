import { useAuth } from "@/hooks/useAuth";

export default function SettingsPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6 max-w-2xl">
      <h2 className="text-2xl font-bold">Settings</h2>
      <div className="glass-card p-6 space-y-4">
        <div>
          <label className="text-xs text-gray-500">Email</label>
          <p className="font-medium">{user?.email}</p>
        </div>
        <div>
          <label className="text-xs text-gray-500">Role</label>
          <p className="font-medium capitalize">{user?.role?.replace("_", " ")}</p>
        </div>
        <div>
          <label className="text-xs text-gray-500">Email Verified</label>
          <p className="font-medium">{user?.is_verified ? "Yes" : "No"}</p>
        </div>
      </div>
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-2">API Configuration</h3>
        <p className="text-sm text-gray-500">
          Backend URL: {import.meta.env.VITE_API_URL || "http://localhost:8000"}
        </p>
      </div>
    </div>
  );
}
