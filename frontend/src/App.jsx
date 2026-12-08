
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://localhost:8000";

function App() {
  const [customers, setCustomers] = useState([]);
  const [recipients, setRecipients] = useState([]);
  const [transfers, setTransfers] = useState([]);

  const [customerId, setCustomerId] = useState("");
  const [recipientId, setRecipientId] = useState("");
  const [amount, setAmount] = useState("");

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [activePage, setActivePage] = useState("dashboard");

  // New customer registration state
  const [newCustomerName, setNewCustomerName] = useState("");
  const [newCustomerEmail, setNewCustomerEmail] = useState("");
  const [customerLoading, setCustomerLoading] = useState(false);

  // Load all customers when the application opens
  useEffect(() => {
    async function loadCustomers() {
      try {
        const response = await fetch(`${API}/customers`);

        if (!response.ok) {
          throw new Error("Could not load customers");
        }

        const data = await response.json();
        setCustomers(data);

        if (data.length > 0) {
          setCustomerId(String(data[0].id));
        }
      } catch (err) {
        setError(err.message);
      }
    }

    loadCustomers();
  }, []);

  // Load recipients and transfers when customer changes
  useEffect(() => {
    if (!customerId) {
      return;
    }

    async function loadCustomerData() {
      try {
        setError("");

        const [recipientResponse, transferResponse] =
          await Promise.all([
            fetch(`${API}/customers/${customerId}/recipients`),
            fetch(`${API}/customers/${customerId}/transfers`)
          ]);

        if (!recipientResponse.ok || !transferResponse.ok) {
          throw new Error("Could not load customer information");
        }

        const recipientData = await recipientResponse.json();
        const transferData = await transferResponse.json();

        setRecipients(recipientData);
        setTransfers(transferData);

        setRecipientId(
          recipientData.length > 0
            ? String(recipientData[0].id)
            : ""
        );
      } catch (err) {
        setError(err.message);
      }
    }

    loadCustomerData();
  }, [customerId]);

  // Calculate transfer fee
  const transferAmount = Number(amount) || 0;
  const fee = Math.max(transferAmount * 0.03, 2);
  const roundedFee = Math.round(fee * 100) / 100;
  const total = transferAmount + roundedFee;

  // Create a new transfer
  async function handleCreateTransfer(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch(`${API}/transfers`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          customerId: Number(customerId),
          recipientId: Number(recipientId),
          amount: Number(amount)
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to create transfer"
        );
      }

      setMessage(`Transfer #${data.id} created successfully!`);
      setAmount("");

      await refreshTransfers();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Refresh transfer history
  async function refreshTransfers() {
    if (!customerId) return;

    try {
      const response = await fetch(
        `${API}/customers/${customerId}/transfers`
      );

      if (response.ok) {
        const data = await response.json();
        setTransfers(data);
      }}
    catch {
  setError("Could not refresh transfers.");
}}
 // Register a new customer
  async function handleRegisterCustomer(event) {
    event.preventDefault();

    setCustomerLoading(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch(`${API}/customers`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          full_name: newCustomerName.trim(),
          email: newCustomerEmail.trim()
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to register customer. Check the details."
        );
      }

      setCustomers((previousCustomers) => [
        ...previousCustomers,
        data
      ]);

      setMessage(`${data.full_name} registered successfully!`);

      setNewCustomerName("");
      setNewCustomerEmail("");
    } catch (err) {
      setError(err.message);
    } finally {
      setCustomerLoading(false);
    }
  }

  // Cancel a pending transfer
  async function handleCancel(transferId) {
    setError("");
    setMessage("");

    try {
      const response = await fetch(
        `${API}/transfers/${transferId}/cancel`,
        { method: "PATCH" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Could not cancel transfer"
        );
      }

      setMessage(`Transfer #${transferId} cancelled.`);
      await refreshTransfers();
    } catch (err) {
      setError(err.message);
    }
  }

  const formatMoney = (value) =>
    `$${Number(value).toFixed(2)}`;

  const pendingCount = transfers.filter(
    (transfer) => transfer.status === "PENDING"
  ).length;

  // Find the currently selected customer
  const selectedCustomer = customers.find(
    (customer) => String(customer.id) === customerId
  );

  // Page titles
  const pageTitles = {
    dashboard: "Dashboard",
    transfers: "Transfers",
    customers: "Customers"
  };

  return (
    <div className="app-layout">

      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">W</div>
          <span>WIREMIT</span>
        </div>

        <p className="menu-label">MAIN MENU</p>

        <button
          type="button"
          className={`menu-item ${
            activePage === "dashboard" ? "active" : ""
          }`}
          onClick={() => setActivePage("dashboard")}
        >
          <span>▦</span> Dashboard
        </button>

        <button
          type="button"
          className={`menu-item ${
            activePage === "transfers" ? "active" : ""
          }`}
          onClick={() => setActivePage("transfers")}
        >
          <span>⇄</span> Transfers
        </button>

        <button
          type="button"
          className={`menu-item ${
            activePage === "customers" ? "active" : ""
          }`}
          onClick={() => setActivePage("customers")}
        >
          <span>♙</span> Customers
        </button>

        <div className="sidebar-footer">
          <div className="avatar">M</div>
          <div>
            <strong>Wiremit Admin</strong>
            <small>Administrator</small>
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <h2>{pageTitles[activePage]}</h2>
            <p>
              {activePage === "dashboard" &&
                "Welcome to your Wiremit transfer platform."}

              {activePage === "transfers" &&
                "Create and manage money transfers."}

              {activePage === "customers" &&
                "View and manage registered customers."}
            </p>
          </div>

          <div className="admin-badge">
            <span className="online-dot"></span>
            System Online
          </div>
        </header>

        {/* NOTIFICATIONS */}
        {message && (
          <div className="success-message">{message}</div>
        )}

        {error && (
          <div className="error-message">{error}</div>
        )}

        {/* DASHBOARD PAGE */}
        {activePage === "dashboard" && (
          <>
            <section className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon">♙</div>
                <p>Total Customers</p>
                <h2>{customers.length}</h2>
              </div>

              <div className="stat-card">
                <div className="stat-icon">⇄</div>
                <p>Customer Transfers</p>
                <h2>{transfers.length}</h2>
              </div>

              <div className="stat-card">
                <div className="stat-icon">◷</div>
                <p>Pending Transfers</p>
                <h2>{pendingCount}</h2>
              </div>
            </section>

            <section className="content-card">
              <div className="section-heading">
                <div>
                  <h2>Welcome to Wiremit</h2>
                  <p>Your money transfer management platform.</p>
                </div>
                <span className="section-icon">↗</span>
              </div>

              <p>
                Manage customers, create transfers, calculate
                transaction fees and monitor transfer statuses
                from one place.
              </p>

              <button
                className="primary-button"
                onClick={() => setActivePage("transfers")}
              >
                Go to Transfers →
              </button>
            </section>

            <section className="content-card">
              <div className="section-heading">
                <div>
                  <h2>Currently Selected Customer</h2>
                  <p>Customer information</p>
                </div>
                <span className="section-icon">♙</span>
              </div>

              {selectedCustomer ? (
                <>
                  <p>
                    <strong>Name: </strong>
                    {selectedCustomer.full_name}
                  </p>

                  <p>
                    <strong>Email: </strong>
                    {selectedCustomer.email}
                  </p>
                </>
              ) : (
                <p className="empty-state">
                  No customer selected.
                </p>
              )}
            </section>
          </>
        )}

        {/* TRANSFERS PAGE */}
        {activePage === "transfers" && (
          <>
            <section className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon">⇄</div>
                <p>Customer Transfers</p>
                <h2>{transfers.length}</h2>
              </div>

              <div className="stat-card">
                <div className="stat-icon">◷</div>
                <p>Pending Transfers</p>
                <h2>{pendingCount}</h2>
              </div>

              <div className="stat-card">
                <div className="stat-icon">♙</div>
                <p>Selected Customer</p>
                <h2>
                  {selectedCustomer
                    ? selectedCustomer.full_name
                    : "None"}
                </h2>
              </div>
            </section>

            {/* CREATE TRANSFER */}
            <section className="content-card">
              <div className="section-heading">
                <div>
                  <h2>Create a Transfer</h2>
                  <p>Send money to a registered recipient.</p>
                </div>
                <span className="section-icon">↗</span>
              </div>

              <form onSubmit={handleCreateTransfer}>
                <div className="form-grid">

                  <div className="form-group">
                    <label>Customer</label>

                    <select
                      value={customerId}
                      onChange={(e) =>
                        setCustomerId(e.target.value)
                      }
                      required
                    >
                      {customers.map((customer) => (
                        <option
                          key={customer.id}
                          value={customer.id}
                        >
                          {customer.full_name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Recipient</label>

                    <select
                      value={recipientId}
                      onChange={(e) =>
                        setRecipientId(e.target.value)
                      }
                      required
                    >
                      {recipients.map((recipient) => (
                        <option
                          key={recipient.id}
                          value={recipient.id}
                        >
                          {recipient.full_name}
                        </option>
                      ))}
                    </select>

                    {recipients.length === 0 && (
                      <small>
                        This customer does not have any registered
                        recipients yet.
                      </small>
                    )}
                  </div>

                  <div className="form-group full-width">
                    <label>Transfer Amount (USD)</label>

                    <input
                      type="number"
                      min="10"
                      max="1000"
                      step="0.01"
                      placeholder="Enter amount (10 - 1000)"
                      value={amount}
                      onChange={(e) =>
                        setAmount(e.target.value)
                      }
                      required
                    />
                  </div>

                </div>

                <div className="fee-summary">
                  <div>
                    <span>
                      Transfer fee (3%, minimum $2)
                    </span>
                    <strong>{formatMoney(roundedFee)}</strong>
                  </div>

                  <div className="total-row">
                    <span>Total amount</span>
                    <strong>{formatMoney(total)}</strong>
                  </div>
                </div>

                <button
                  className="primary-button"
                  type="submit"
                  disabled={
                    loading ||
                    !customerId ||
                    !recipientId ||
                    transferAmount < 10 ||
                    transferAmount > 1000
                  }
                >
                  {loading
                    ? "Processing..."
                    : "Create Transfer →"}
                </button>
              </form>
            </section>

            {/* TRANSFER HISTORY */}
            <section className="content-card history-card">
              <div className="section-heading">
                <div>
                  <h2>Recent Transfers</h2>
                  <p>
                    Transfer history for the selected customer.
                  </p>
                </div>

                <button
                  className="refresh-button"
                  onClick={refreshTransfers}
                >
                  ↻ Refresh
                </button>
              </div>

              {transfers.length === 0 ? (
                <p className="empty-state">
                  No transfers found.
                </p>
              ) : (
                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>Transfer ID</th>
                        <th>Recipient</th>
                        <th>Amount</th>
                        <th>Fee</th>
                        <th>Status</th>
                        <th>Action</th>
                      </tr>
                    </thead>

                    <tbody>
                      {transfers.map((transfer) => {
                        const recipient = recipients.find(
                          (item) =>
                            item.id === transfer.recipient_id
                        );

                        return (
                          <tr key={transfer.id}>
                            <td>#{transfer.id}</td>

                            <td>
                              {recipient?.full_name ||
                                `Recipient #${transfer.recipient_id}`}
                            </td>

                            <td>
                              {formatMoney(transfer.amount)}
                            </td>

                            <td>
                              {formatMoney(transfer.fee)}
                            </td>

                            <td>
                              <span
                                className={`status ${transfer.status.toLowerCase()}`}
                              >
                                {transfer.status}
                              </span>
                            </td>

                            <td>
                              {transfer.status === "PENDING" ? (
                                <button
                                  className="cancel-button"
                                  onClick={() =>
                                    handleCancel(transfer.id)
                                  }
                                >
                                  Cancel
                                </button>
                              ) : (
                                <span className="no-action">
                                  —
                                </span>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </>
        )}

        {/* CUSTOMERS PAGE */}
        {activePage === "customers" && (
          <section className="content-card">

            {/* CUSTOMER REGISTRATION */}
            <div className="section-heading">
              <div>
                <h2>Register New Customer</h2>
                <p>
                  Add a new customer to the Wiremit platform.
                </p>
              </div>

              <span className="section-icon">+</span>
            </div>

            <form onSubmit={handleRegisterCustomer}>
              <div className="form-grid">

                <div className="form-group">
                  <label>Full Name</label>

                  <input
                    type="text"
                    placeholder="Enter customer's full name"
                    value={newCustomerName}
                    onChange={(e) =>
                      setNewCustomerName(e.target.value)
                    }
                    minLength={2}
                    maxLength={150}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Email Address</label>

                  <input
                    type="email"
                    placeholder="Enter customer's email"
                    value={newCustomerEmail}
                    onChange={(e) =>
                      setNewCustomerEmail(e.target.value)
                    }
                    required
                  />
                </div>

              </div>

              <button
                type="submit"
                className="primary-button"
                disabled={customerLoading}
              >
                {customerLoading
                  ? "Registering..."
                  : "Register Customer →"}
              </button>
            </form>

            <div className="section-heading">
              <div>
                <h2>Registered Customers</h2>
                <p>
                  All customers registered on the Wiremit platform.
                </p>
              </div>

              <span className="section-icon">♙</span>
            </div>

            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon">♙</div>
                <p>Total Registered Customers</p>
                <h2>{customers.length}</h2>
              </div>
            </div>

            {customers.length === 0 ? (
              <p className="empty-state">
                No customers found.
              </p>
            ) : (
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Customer ID</th>
                      <th>Full Name</th>
                      <th>Email Address</th>
                      <th>Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {customers.map((customer) => (
                      <tr key={customer.id}>
                        <td>#{customer.id}</td>
                        <td>{customer.full_name}</td>
                        <td>{customer.email}</td>
                        <td>
                          <button
                            className="refresh-button"
                            onClick={() => {
                              setCustomerId(String(customer.id));
                              setActivePage("transfers");
                              setMessage(
                                `Selected ${customer.full_name}`
                              );
                              setError("");
                            }}
                          >
                            View Transfers
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        <footer className="footer">
          © 2026 Wiremit Money Transfer. All rights reserved.
        </footer>

      </main>
    </div>
  );
}

export default App;
