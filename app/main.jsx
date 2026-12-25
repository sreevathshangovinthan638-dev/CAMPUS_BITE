const title = "CampusBite · PSGCAS",
  roles = ["student", "faculty"],
  campus = true;
import React, { useState as state, useEffect } from "react";
import { createRoot } from "react-dom/client";
import axios from "axios";
import { QRCodeSVG } from "qrcode.react";
import "./theme.css";
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || "/api" });
const auth = () => ({ Authorization: "Bearer " + sessionStorage.token });
function Form({ submit, children, label }) {
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        let f = e.target;
        if (await submit(Object.fromEntries(new FormData(f)))) f.reset();
      }}
    >
      {children}
      <button>{label}</button>
    </form>
  );
}
const field = (name, placeholder, type = "text", required = true) => (
  <input {...{ name, placeholder, type, required }} aria-label={placeholder} />
);
function App() {
  const previous = React.useRef({}),
    [notice, tell] = state("");
  useEffect(() => {
    if (!x) {
      previous.current = {};
      tell("");
      return;
    }
    for (const item of x.orders || x.applications || []) {
      if (
        previous.current[item.id] &&
        previous.current[item.id] !== item.status
      )
        tell((item.title || "Order #" + item.id) + " · " + item.status);
      previous.current[item.id] = item.status;
    }
  });
  const [x, set] = state(null),
    [error, msg] = state(""),
    [signup, mode] = state(false),
    [logged, login] = state(!!sessionStorage.token);
  function logout() {
    sessionStorage.removeItem("token");
    set(null);
    login(false);
  }
  function fail(e) {
    if (e.response?.status === 401) logout();
    msg(JSON.stringify(e.response?.data || e.message));
    return false;
  }
  async function load() {
    try {
      let r = await api.get("/work", { headers: auth() });
      set(r.data);
    } catch (e) {
      fail(e);
    }
  }
  useEffect(() => {
    if (logged) {
      load();
      let id = setInterval(load, 10000);
      return () => clearInterval(id);
    }
  }, [logged]);
  async function send(action, data = {}) {
    msg("");
    try {
      let body = { action, ...data };
      if (data.file) {
        body = new FormData();
        Object.entries({ action, ...data }).forEach(([k, v]) =>
          body.append(k, v),
        );
      }
      let r = await api.post("/work", body, {
        headers: auth(),
        responseType: action === "bill" ? "blob" : "json",
      });
      if (action === "bill") {
        let a = document.createElement("a");
        a.href = URL.createObjectURL(r.data);
        a.download = "receipt.pdf";
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 2000);
      } else if (r.data.url) location.assign(r.data.url);
      else set(r.data);
      return true;
    } catch (e) {
      return fail(e);
    }
  }
  return (
    <>
      {import.meta.env.VITE_API_URL && (
        <aside>
          Public demonstration · Use fictional data only. Never enter personal
          information.
        </aside>
      )}
      <header>
        <strong>{title}</strong>
        {x && <button onClick={logout}>{x.user} · Sign out</button>}
      </header>
      {notice && (
        <aside role="status">
          {notice} <button onClick={() => tell("")}>Dismiss</button>
        </aside>
      )}
      {error && <aside role="alert">{error}</aside>}
      {!logged ? (
        <main className="gate">
          <small>01 / ACCOUNT</small>
          <h1>{signup ? "Join " + title : "Welcome back"}</h1>
          <Form
            label={signup ? "Create account" : "Sign in"}
            submit={async (data) => {
              try {
                if (signup) await api.post("/register", data);
                sessionStorage.token = (
                  await api.post("/login", data)
                ).data.access;
                msg("");
                login(true);
                return true;
              } catch (e) {
                return fail(e);
              }
            }}
          >
            {field("username", "Username")}
            {field("password", "Password · 10+ characters", "password")}
            {signup && (
              <select name="role">
                {roles.map((r) => (
                  <option key={r}>{r}</option>
                ))}
              </select>
            )}
          </Form>
          <button className="quiet" onClick={() => mode(!signup)}>
            {signup ? "Back to sign in" : "Create account"}
          </button>
        </main>
      ) : (
        x && <Panel {...{ x, send, msg }} />
      )}
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);

function Panel({ x, send, msg }) {
  const [q, search] = state(""),
    [cat, filter] = state(""),
    [cart, bag] = state({});
  const items = x.foods.filter((f) => cart[f.id]),
    admin = x.role === "admin";
  function add(f, n = 1) {
    bag((c) => ({
      ...c,
      [f.id]: Math.max(0, Math.min(f.stock, (c[f.id] || 0) + n)),
    }));
  }
  function voice(lang) {
    const R = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!R) return msg("Speech unavailable");
    let r = new R();
    r.lang = lang;
    r.onresult = (e) => {
      let s = e.results[0][0].transcript.toLowerCase();
      let f = x.foods.find(
        (f) =>
          s.includes(f.name.toLowerCase()) ||
          s.includes(
            {
              "Masala dosa": "தோசை",
              "Filter coffee": "காபி",
              "Lemon rice": "எலுமிச்சை சாதம்",
              Idli: "இட்லி",
              "Mango lassi": "லஸ்ஸி",
              "Veg biryani": "பிரியாணி",
            }[f.name] || "---",
          ),
      );
      if (f) add(f);
      else search(s);
    };
    r.start();
  }
  return (
    <main>
      <section className="banner row">
        <div style={{ flex: 1 }}>
          <small>
            {x.role} / {x.faculty ? "Priority pickup" : "Today's kitchen"}
          </small>
          <h1>
            {admin
              ? "Service desk"
              : campus
                ? "Skip the queue"
                : "Fresh from the kitchen"}
          </h1>
          {x.offers.map((o) => (
            <span key={o.id}>
              {o.code} · {o.percent}% off　
            </span>
          ))}
        </div>
        <QRCodeSVG
          value={import.meta.env.VITE_MENU_URL || location.origin}
          size={100}
        />
      </section>
      {admin && (
        <article>
          <h2>
            ₹{x.sales.amount || 0} · {x.sales.count} completed
          </h2>
          <details>
            <summary>
              Customer activity · {x.customers.length} accounts shown
            </summary>
            {x.customers.map((c) => (
              <p key={c.username}>
                {c.username} · {c.purchases} orders ·{" "}
                {c.is_active ? "Active" : "Inactive"}
              </p>
            ))}
          </details>
          <details>
            <summary>Top dishes by completed units</summary>
            {x.popular.map((d) => (
              <p key={d.food_name}>
                {d.food_name} · {d.units}
              </p>
            ))}
          </details>
          {campus && (
            <details>
              <summary>Manage pickup slots · IST</summary>
              {x.windows.map((w) => (
                <p key={w.start}>
                  {new Date(w.start).toLocaleString("en-IN", {
                    timeZone: "Asia/Kolkata",
                  })}{" "}
                  · {w.taken}/{w.capacity} reserved
                </p>
              ))}
              <Form label="Save capacity" submit={(d) => send("slot", d)}>
                {field("start", "Pickup time", "datetime-local")}
                {field("capacity", "Capacity", "number")}
              </Form>
            </details>
          )}
          <details>
            <summary>Rename category</summary>
            <Form label="Rename" submit={(d) => send("category", d)}>
              <select name="id">
                {x.categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
              {field("name", "New category")}
            </Form>
          </details>
          <Form label="Save by name" submit={(d) => send("food", d)}>
            {field("name", "Dish")}
            {field("category", "Category")}
            {field("stock", "Stock", "number")}
            {field("price", "Price", "number")}
          </Form>
        </article>
      )}
      <div className="row">
        <input
          placeholder="Search menu"
          value={q}
          onChange={(e) => search(e.target.value)}
        />
        <select onChange={(e) => filter(e.target.value)}>
          <option value="">All categories</option>
          {[...new Set(x.foods.map((f) => f.category))].map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        {campus &&
          ["ta-IN", "en-IN"].map((l) => (
            <button key={l} onClick={() => voice(l)}>
              Speak · {l}
            </button>
          ))}
      </div>
      <div className="gridbox">
        {x.foods
          .filter(
            (f) =>
              (!cat || f.category === cat) &&
              f.name.toLowerCase().includes(q.toLowerCase()),
          )
          .map((f) => (
            <article key={f.id}>
              <small>
                {f.category} / {f.stock} left
              </small>
              <h2>{f.name}</h2>
              {f.match > 0.25 && <p>Based on past orders</p>}
              <button disabled={!f.stock} onClick={() => add(f)}>
                + Add · ₹{f.price}
              </button>{" "}
              {cart[f.id] > 0 && (
                <button className="quiet" onClick={() => add(f, -1)}>
                  − {cart[f.id]}
                </button>
              )}
            </article>
          ))}
      </div>
      {items.length > 0 && (
        <aside>
          <h2>Bag · ₹{items.reduce((s, f) => s + cart[f.id] * f.price, 0)}</h2>
          {items.map((f) => (
            <p key={f.id}>
              {f.name} × {cart[f.id]}
            </p>
          ))}
          <Form
            label="Place order"
            submit={async (d) => {
              if (
                await send("order", {
                  ...d,
                  cart: Object.fromEntries(
                    items.map((f) => [f.id, cart[f.id]]),
                  ),
                })
              )
                bag({});
            }}
          >
            {field("coupon", "Coupon", "text", false)}
            {campus && (
              <select required name="slot">
                <option value="">Select pickup</option>
                {x.slots.map((s, i) => (
                  <option key={s.id} value={s.id}>
                    {s.label} · {s.free} open {i === 0 ? "· Recommended" : ""}
                  </option>
                ))}
              </select>
            )}
            <select name="pay">
              <option value="cash">Pay at counter</option>
              {x.sandbox && <option value="stripe">Stripe test</option>}
            </select>
          </Form>
        </aside>
      )}
      <h2>Orders · updates every 10s</h2>
      {x.orders.map((o) => (
        <article key={o.id}>
          <small>
            #{o.id} / {o.name} / {o.status} {o.pickup}
          </small>
          <p>
            {o.lines} · ₹{o.total}
          </p>
          {o.verify && (
            <button onClick={() => send("verify", o)}>Verify payment</button>
          )}{" "}
          <button onClick={() => send("bill", o)}>PDF bill</button>{" "}
          {o.code && (
            <details>
              <summary>Show pickup QR</summary>
              <QRCodeSVG value={o.code} />
              <code>{o.code}</code>
            </details>
          )}
          {admin && o.status === "preparing" && (
            <Form
              label="Confirm pickup"
              submit={(d) => send("status", { id: o.id, code: d.code.trim() })}
            >
              {field("code", "Scan or type pickup code")}
            </Form>
          )}
          {admin && o.status === "pending" && (
            <button onClick={() => send("status", o)}>Advance</button>
          )}
          {o.name === x.user && o.status === "completed" && (
            <Form submit={(d) => send("rate", { ...d, id: o.id })} label="Rate">
              <select name="stars">
                {[5, 4, 3, 2, 1].map((n) => (
                  <option key={n}>{n}</option>
                ))}
              </select>
              {field("comment", "Feedback")}
            </Form>
          )}
        </article>
      ))}
      {!campus && (
        <>
          <h2>Reserve a table · on the hour or half hour</h2>
          <Form label="Reserve" submit={(d) => send("book", d)}>
            {field("when", "Date", "datetime-local")}
            {field("guests", "Guests", "number")}
            {field("phone", "Phone")}
          </Form>
          {x.bookings.map((b) => (
            <p key={b.id}>
              {b.date} · {b.time} · {b.guests} guests
            </p>
          ))}
        </>
      )}
    </main>
  );
}
