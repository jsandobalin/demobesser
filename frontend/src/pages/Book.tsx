import React from "react";
import { TableBlock } from "../components/runtime/TableBlock";
import { MethodButton } from "../components/MethodButton";

const Book: React.FC = () => {
  return (
    <div id="page-book-0">
    <div id="ibf0h" style={{"display": "flex", "height": "100vh", "fontFamily": "Arial, sans-serif", "--chart-color-palette": "default"}}>
      <nav id="imhlv" style={{"width": "250px", "background": "linear-gradient(135deg, #4b3c82 0%, #5a3d91 100%)", "color": "white", "padding": "20px", "overflowY": "auto", "display": "flex", "flexDirection": "column", "--chart-color-palette": "default"}}>
        <h2 id="iez51" style={{"marginTop": "0", "fontSize": "24px", "marginBottom": "30px", "fontWeight": "bold", "--chart-color-palette": "default"}}>{"BESSER"}</h2>
        <div id="i17qw" style={{"display": "flex", "flexDirection": "column", "flex": "1", "--chart-color-palette": "default"}}>
          <a id="i9j9z" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "rgba(255,255,255,0.2)", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/book">{"Book"}</a>
          <a id="i3ok2" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/member">{"Member"}</a>
          <a id="ipoff" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/loan">{"Loan"}</a>
          <a id="i6osx" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/author">{"Author"}</a>
          <a id="ici3o" style={{"color": "white", "textDecoration": "none", "padding": "10px 15px", "display": "block", "background": "transparent", "borderRadius": "4px", "marginBottom": "5px", "--chart-color-palette": "default"}} href="/library">{"Library"}</a>
        </div>
        <p id="icpnh" style={{"marginTop": "auto", "paddingTop": "20px", "borderTop": "1px solid rgba(255,255,255,0.2)", "fontSize": "11px", "opacity": "0.8", "textAlign": "center", "--chart-color-palette": "default"}}>{"© 2026 BESSER. All rights reserved."}</p>
      </nav>
      <main id="il024" style={{"flex": "1", "padding": "40px", "overflowY": "auto", "background": "#f5f5f5", "--chart-color-palette": "default"}}>
        <h1 id="iha94" style={{"marginTop": "0", "color": "#333", "fontSize": "32px", "marginBottom": "10px", "--chart-color-palette": "default"}}>{"Book"}</h1>
        <p id="icigk" style={{"color": "#666", "marginBottom": "30px", "--chart-color-palette": "default"}}>{"Manage Book data"}</p>
        <TableBlock id="table-book-0" styles={{"width": "100%", "minHeight": "400px", "--chart-color-palette": "default"}} title="Book List" options={{"showHeader": true, "stripedRows": false, "showPagination": true, "rowsPerPage": 5, "actionButtons": true, "columns": [{"label": "Title", "column_type": "field", "field": "title", "type": "str", "required": true}, {"label": "Isbn", "column_type": "field", "field": "isbn", "type": "str", "required": true}, {"label": "PublicationDate", "column_type": "field", "field": "publicationDate", "type": "date", "required": true}, {"label": "CopiesAvailable", "column_type": "field", "field": "copiesAvailable", "type": "int", "required": true}, {"label": "IsLoanedIn", "column_type": "lookup", "path": "isLoanedIn", "entity": "Loan", "field": "loanId", "type": "list", "required": false}, {"label": "WrittenBy", "column_type": "lookup", "path": "writtenBy", "entity": "Author", "field": "authorId", "type": "str", "required": true}], "formColumns": [{"column_type": "field", "field": "title", "label": "title", "type": "str", "required": true, "defaultValue": null}, {"column_type": "field", "field": "isbn", "label": "isbn", "type": "str", "required": true, "defaultValue": null}, {"column_type": "field", "field": "publicationDate", "label": "publicationDate", "type": "date", "required": true, "defaultValue": null}, {"column_type": "field", "field": "copiesAvailable", "label": "copiesAvailable", "type": "int", "required": true, "defaultValue": null}, {"column_type": "lookup", "path": "writtenBy", "field": "writtenBy", "lookup_field": "authorId", "entity": "Author", "type": "str", "required": true}, {"column_type": "lookup", "path": "library", "field": "library", "lookup_field": "libraryId", "entity": "Library", "type": "str", "required": true}, {"column_type": "lookup", "path": "isLoanedIn", "field": "isLoanedIn", "lookup_field": "loanId", "entity": "Loan", "type": "list", "required": false}]}} dataBinding={{"entity": "Book", "endpoint": "/book/"}} />
        <div id="i35oe" style={{"marginTop": "20px", "display": "flex", "gap": "10px", "flexWrap": "wrap", "--chart-color-palette": "default"}}>
          <MethodButton id="itgnn" className="action-button-component" style={{"display": "inline-flex", "alignItems": "center", "padding": "6px 14px", "background": "linear-gradient(90deg, #2563eb 0%, #1e40af 100%)", "color": "#fff", "textDecoration": "none", "borderRadius": "4px", "fontSize": "13px", "fontWeight": "600", "letterSpacing": "0.01em", "cursor": "pointer", "border": "none", "boxShadow": "0 1px 4px rgba(37,99,235,0.10)", "transition": "background 0.2s", "--chart-color-palette": "default"}} label="checkOut" instanceSourceTableId="table-book-0" />
        </div>
      </main>
    </div>    </div>
  );
};

export default Book;
