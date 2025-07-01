import React, { useEffect, useState } from "react";
import api from "../api";
import { useAuth } from "../auth";

export default function Notifications() {
  const { token, user } = useAuth();
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    if (!token || !user) return;
    api
      .get("/notifications")
      .then((res) => setNotifications(res.data));
    // WebSocket for real-time notifications
    const ws = new window.WebSocket(
      `ws://${window.location.hostname}:8000/ws/notifications/${user.username}`
    );
    ws.onmessage = (event) => {
      setNotifications((prev) => [
        {
          _id: Date.now(),
          message: event.data,
          timestamp: new Date(),
          read: false,
        },
        ...prev,
      ]);
    };
    return () => ws.close();
  }, [token, user]);

  const markRead = async (id) => {
    await api.post(`/notifications/read/${id}`, {});
    setNotifications(
      notifications.map((n) => (n._id === id ? { ...n, read: true } : n))
    );
  };

  return (
    <div>
      <h4>Notifications</h4>
      <ul>
        {notifications.map((n) => (
          <li key={n._id} style={{ opacity: n.read ? 0.5 : 1 }}>
            {n.message} <small>{new Date(n.timestamp).toLocaleString()}</small>
            {!n.read && (
              <button onClick={() => markRead(n._id)}>Mark as read</button>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
