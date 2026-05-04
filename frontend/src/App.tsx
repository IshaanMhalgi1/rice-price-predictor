import { useState, useEffect } from "react";
import { predictPrice } from "./api";
import logo from "./assets/logo.png";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [states, setStates] = useState<string[]>([]);
  const [districts, setDistricts] = useState<string[]>([]);
  const [markets, setMarkets] = useState<string[]>([]);
  const [varieties, setVarieties] = useState<string[]>([]);
  const [grades, setGrades] = useState<string[]>([]);
  const [darkMode, setDarkMode] = useState(true);

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, [darkMode]);

  useEffect(() => {
    const saved = localStorage.getItem("theme");
    if (saved === "dark") setDarkMode(true);
    else setDarkMode(false);
  }, []);

  useEffect(() => {
    localStorage.setItem("theme", darkMode ? "dark" : "light");
  }, [darkMode]);

  useEffect(() => {
    fetch("http://localhost:8000/states")
      .then((res) => res.json())
      .then(setStates);

    fetch("http://localhost:8000/varieties")
      .then((res) => res.json())
      .then(setVarieties);

    fetch("http://localhost:8000/grades")
      .then((res) => res.json())
      .then(setGrades);
  }, []);

  const [form, setForm] = useState({
    state: "",
    district: "",
    market: "",
    variety: "",
    grade: "",
    date: "",
  });
  useEffect(() => {
    if (!form.state) return;

    fetch(`http://localhost:8000/districts?state=${form.state}`)
      .then((res) => res.json())
      .then((data) => {
        console.log("Districts:", data);
        setDistricts(data);
      });
  }, [form.state]);

  useEffect(() => {
    if (!form.district) return;

    fetch(`http://localhost:8000/markets?district=${form.district}`)
      .then((res) => res.json())
      .then(setMarkets);
  }, [form.district]);

  const [result, setResult] = useState<number | null>(null);

  const handleChange = (e: any) => {
    const { name, value } = e.target;

    if (name === "state") {
      setForm({
        ...form,
        state: value,
        district: "",
        market: "",
      });
      setDistricts([]);
      setMarkets([]);
    } else if (name === "district") {
      setForm({
        ...form,
        district: value,
        market: "",
      });
      setMarkets([]);
    } else {
      setForm({ ...form, [name]: value });
    }
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError("");

    try {
      const res = await predictPrice(form);
      if (res.error) {
        setError(res.error);
        return;
      }
      setResult(res.predicted_price);
    } catch (e) {
      setError("Prediction failed");
    }

    setLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-white text-black dark:bg-green-950 dark:text-white transition-colors duration-300">
      <img
        src="/grain.png"
        className="absolute inset-0 w-full h-full object-cover 
             opacity-40 dark:opacity-20 blur-sm"
      />
      <div className="absolute top-4 right-4">
        <button
          onClick={() => setDarkMode(!darkMode)}
          className="px-3 py-1 rounded-lg border border-green-400 dark:border-gray-500 text-sm bg-green-200 dark:bg-green-800"
        >
          {darkMode ? "🌙 Dark" : "☀️ Light"}
        </button>
      </div>
      <div className="bg-gray-100 dark:bg-green-900/60 backdrop-blur-md border border-green-800 p-8 rounded-2xl shadow-lg w-full max-w-3xl">
        {loading && (
          <p className="text-center mt-4 text-green-400">Predicting...</p>
        )}
        <div className="flex flex-col items-center mb-6">
          <img
            src={logo}
            alt="Logo"
            className="w-40 mb-2 drop-shadow-[0_0_10px_rgba(255,255,255,0.2)]"
          />
          <h1 className="text-2xl font-semibold tracking-wide">
            Rice Price Predictor
          </h1>
        </div>

        <div className="grid grid-cols-2 gap-4">
          {/* STATE */}
          <select
            name="state"
            value={form.state}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          >
            <option value="">Select State</option>
            {states.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>

          {/* DISTRICT */}
          <select
            name="district"
            value={form.district}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          >
            <option value="">Select District</option>
            {districts.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>

          {/* MARKET */}
          <select
            name="market"
            value={form.market}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          >
            <option value="">Select Market</option>
            {markets.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>

          {/* VARIETY */}
          <select
            name="variety"
            value={form.variety}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          >
            <option value="">Select Variety</option>
            {varieties.map((v) => (
              <option key={v} value={v}>
                {v}
              </option>
            ))}
          </select>

          {/* GRADE */}
          <select
            name="grade"
            value={form.grade}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          >
            <option value="">Select Grade</option>
            {grades.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>

          {/* DATE PICKER */}
          <input
            type="date"
            name="date"
            value={form.date}
            onChange={handleChange}
            className="
bg-white text-black
dark:bg-green-950/60 dark:text-white
border border-gray-300 dark:border-green-800
rounded-lg p-2 w-full
focus:outline-none focus:ring-2 focus:ring-green-500
"
          />

          {/* BUTTON */}
          <button
            onClick={handleSubmit}
            className="bg-green-600 hover:bg-green-700 active:scale-95 transition-all duration-200 text-white p-3 rounded-lg w-full font-semibold"
          >
            Predict Price
          </button>

          {/* RESULT */}
          {result && (
            <div
              className="
    mt-6 p-6 rounded-xl text-center
    bg-green-50 text-green-900
    dark:bg-green-900/30 dark:text-green-300
    border border-green-300 dark:border-green-700
    shadow-md backdrop-blur-sm
  "
            >
              <p className="text-sm opacity-70">Predicted Price</p>

              <p
                className="
      text-4xl font-bold mt-2
      text-green-700 dark:text-green-400
    "
              >
                ₹{result.toFixed(2)}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
