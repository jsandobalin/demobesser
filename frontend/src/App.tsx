import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { TableProvider } from "./contexts/TableContext";
import Book from "./pages/Book";
import Member from "./pages/Member";
import Loan from "./pages/Loan";
import Author from "./pages/Author";
import Library from "./pages/Library";

function App() {
  return (
    <TableProvider>
      <div className="app-container">
        <main className="app-main">
          <Routes>
            <Route path="/book" element={<Book />} />
            <Route path="/member" element={<Member />} />
            <Route path="/loan" element={<Loan />} />
            <Route path="/author" element={<Author />} />
            <Route path="/library" element={<Library />} />
            <Route path="/" element={<Navigate to="/book" replace />} />
            <Route path="*" element={<Navigate to="/book" replace />} />
          </Routes>
        </main>
      </div>
    </TableProvider>
  );
}
export default App;
