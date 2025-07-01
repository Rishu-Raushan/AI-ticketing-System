import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";
import { useAuth } from "../auth";

function TicketDetail() {
  const { id } = useParams();
  const { token } = useAuth();
  const [ticket, setTicket] = useState(null);
  const [comments, setComments] = useState([]);
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");
  const [attachments, setAttachments] = useState([]);
  const [file, setFile] = useState(null);

  useEffect(() => {
    api
      .get(`/tickets?skip=0&limit=100`)
      .then((res) => {
        const t = res.data.find((t) => t._id === id || t.id === id);
        setTicket(t);
      });
    api
      .get(`/tickets/${id}/comments`)
      .then((res) => setComments(res.data));
    api
      .get(`/files/ticket/${id}`)
      .then((res) => setAttachments(res.data));
  }, [id, token]);

  const handleComment = async (e) => {
    e.preventDefault();
    setError("");
    try {
      // Send the comment as a string directly, not an object
      await api.post(`/tickets/${id}/comment`, comment);
      setComment("");
      const res = await api.get(`/tickets/${id}/comments`);
      setComments(res.data);
    } catch (err) {
      console.error("Error adding comment:", err);
      setError(`Failed to add comment: ${err.response?.data?.detail || err.message}`);
    }
  };

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    await api.post(`/files/upload/${id}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    setFile(null);
    const res = await api.get(`/files/ticket/${id}`);
    setAttachments(res.data);
  };

  if (ticket === undefined) return <div>Ticket not found.</div>;
  if (!ticket) return <div>Loading...</div>;

  return (
    <div>
      <h2>Ticket Detail</h2>
      <div>
        <b>Title:</b> {ticket.title}
      </div>
      <div>
        <b>Description:</b> {ticket.description}
      </div>
      <div>
        <b>Status:</b> {ticket.status}
      </div>
      <h3>Comments</h3>
      <ul>
        {comments.map((c) => (
          <li key={c._id}>
            {c.comment} <i>({new Date(c.timestamp).toLocaleString()})</i>
          </li>
        ))}
      </ul>
      <form onSubmit={handleComment}>
        <input
          type="text"
          placeholder="Add comment"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
        <button type="submit">Add</button>
      </form>
      {error && <div style={{ color: "red" }}>{error}</div>}
      <h3>Attachments</h3>
      <ul>
        {attachments.map((a) => (
          <li key={a.filename}>
            <a
              href={`/api/files/download/${a.filename}`}
              target="_blank"
              rel="noopener noreferrer"
            >
              {a.original}
            </a>
          </li>
        ))}
      </ul>
      <form onSubmit={handleFileUpload}>
        <input type="file" onChange={(e) => setFile(e.target.files[0])} />
        <button type="submit">Upload</button>
      </form>
    </div>
  );
}

export default TicketDetail;
