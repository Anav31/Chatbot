import axios from "axios";

const API_BASE_URL =
  "http://127.0.0.1:8000";

export const sendMessage =
  async (
    sessionId,
    message
  ) => {

    const response =
      await axios.post(

        `${API_BASE_URL}/chat/`,

        {
          session_id: sessionId,
          message: message
        }
      );

    return response.data;
  };