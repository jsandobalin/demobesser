import React from "react";
import { TableBlock } from "../components/runtime/TableBlock";

const Loan: React.FC = () => {
  return (
    <div id="page-loan-2">
    <div id="i1aro" style={{"display": "flex", "height": "100vh", "fontFamily": "Arial, sans-serif", "--chart-color-palette": "default"}}>
      <nav id="i7rcs" style={{"width": "250px", "background": "linear-gradient(135deg, #4b3c82 0%, #5a3d91 100%)", "color": "white", "padding": "20px", "overflowY": "auto", "display": "flex", "flexDirection": "column", "--chart-color-palette": "default"}}>
        <h2 id="iwxls" style={{"marginTop": "0", "fontSize": "24px", "marginBottom": "30px", "fontWeight": "bold", "--chart-color-palette": "default"}}>{"BESSER"}</h2>
        <div id="iwipq" style={{"display": "flex", "flexDirection": "column", "flex": "1", "--chart-color-palette": "default"}}>
          <a id="ifeei" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/book">{"Book"}</a>
          <a id="i06vv" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/member">{"Member"}</a>
          <a id="imvvn" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "rgba(255,255,255,0.2)", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/loan">{"Loan"}</a>
          <a id="iwvyh" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/author">{"Author"}</a>
          <a id="iiaew" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/library">{"Library"}</a>
        </div>
        <p id="i08vd" style={{"marginTop": "auto", "paddingTop": "20px", "borderTop": "1px solid rgba(255,255,255,0.2)", "fontSize": "11px", "opacity": "0.8", "textAlign": "center", "--chart-color-palette": "default"}}>{"© 2026 BESSER. All rights reserved."}</p>
      </nav>
      <main id="ift0s" style={{"flex": "1", "padding": "40px", "overflowY": "auto", "background": "#f5f5f5", "--chart-color-palette": "default"}}>
        <h1 id="i82oq" style={{"marginTop": "0", "color": "#333", "fontSize": "32px", "marginBottom": "10px", "--chart-color-palette": "default"}}>{"Loan"}</h1>
        <p id="iiqdr" style={{"color": "#666", "marginBottom": "30px", "--chart-color-palette": "default"}}>{"Manage Loan data"}</p>
        <TableBlock id="table-loan-2" styles={{"width": "100%", "minHeight": "400px", "--chart-color-palette": "default"}} title="Loan List" options={{"showHeader": true, "stripedRows": false, "showPagination": true, "rowsPerPage": 5, "actionButtons": true, "columns": [{"label": "LoanId", "column_type": "field", "field": "loanId", "type": "str", "required": true}, {"label": "LoanDate", "column_type": "field", "field": "loanDate", "type": "date", "required": true}, {"label": "DueDate", "column_type": "field", "field": "dueDate", "type": "date", "required": true}, {"label": "ReturnDate", "column_type": "field", "field": "returnDate", "type": "date", "required": true}], "formColumns": [{"column_type": "field", "field": "loanId", "label": "loanId", "type": "str", "required": true, "defaultValue": null}, {"column_type": "field", "field": "loanDate", "label": "loanDate", "type": "date", "required": true, "defaultValue": null}, {"column_type": "field", "field": "dueDate", "label": "dueDate", "type": "date", "required": true, "defaultValue": null}, {"column_type": "field", "field": "returnDate", "label": "returnDate", "type": "date", "required": true, "defaultValue": null}, {"column_type": "lookup", "path": "member", "field": "member", "lookup_field": "memberId", "entity": "Member", "type": "str", "required": true}, {"column_type": "lookup", "path": "book", "field": "book", "lookup_field": "title", "entity": "Book", "type": "str", "required": true}]}} dataBinding={{"entity": "Loan", "endpoint": "/loan/"}} />
      </main>
    </div>    </div>
  );
};

export default Loan;
