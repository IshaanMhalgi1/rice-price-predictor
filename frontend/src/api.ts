import axios from "axios";

const API = "http://localhost:8000";

export const predictPrice = async (data: any) => {
  const res = await axios.post(`${API}/predict`, data);
  return res.data;
};