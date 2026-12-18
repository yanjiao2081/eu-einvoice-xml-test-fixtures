# eu-einvoice-xml-test-fixtures

Clean, 100% synthetic **EN 16931 European e-invoice XML test fixtures** covering **Germany (XRechnung 3.0 UBL & CII)** and **France (Factur-X / ZUGFeRD EN 16931 CII)**, with a zero-dependency Python verification script.

All company names, addresses, tax identifiers, SIREN/SIRET numbers, email addresses (`.invalid`), and IBAN values are purely fictional test data with zero real PII.

Maintained by **BrightGrid Studio** under the MIT License.

---

## Regulatory Context (Germany 2025–2027 & France 2026–2027)

- **Germany (Wachstumschancengesetz / XRechnung & ZUGFeRD)**:
  - **Since Jan 1, 2025**: Domestic B2B businesses must be able to receive EN 16931 structured e-invoices.
  - **2027–2028**: Phased mandatory B2B e-invoice issuance (from Jan 1, 2027 for larger turnover thresholds; full rollout Jan 1, 2028).
  - Common syntaxes: **XRechnung 3.0** (OASIS UBL 2.1 or UN/CEFACT CII) and **ZUGFeRD 2.x** (EN 16931 profile embedded in PDF/A-3).
- **France (Réforme de la Facturation Électronique / Factur-X)**:
  - **Sept 1, 2026**: Mandatory reception for all VAT-registered businesses; mandatory issuance for large and mid-cap enterprises.
  - **Sept 1, 2027**: Mandatory issuance extended to SMEs and micro-enterprises.
  - Common hybrid/XML standard: **Factur-X 1.0** (EN 16931 CII profile, structurally aligned with ZUGFeRD 2.x).

---

## Included Fixtures

| File | Standard & Syntax | Profile / CustomizationID | Highlights |
| --- | --- | --- | --- |
| [`samples/xrechnung_ubl_sample.xml`](samples/xrechnung_ubl_sample.xml) | XRechnung 3.0 (OASIS UBL 2.1) | `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0` | DE B2B invoice (`Example Consulting GmbH` → `Sample Client AG`), Leitweg-ID `BuyerReference`, 19% VAT, SEPA `PaymentMeansCode` 58. |
| [`samples/xrechnung_cii_sample.xml`](samples/xrechnung_cii_sample.xml) | XRechnung 3.0 (UN/CEFACT CII) | `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0` | Mixed-VAT DE fixture (7% reduced + 19% standard) with two `ApplicableTradeTax` blocks and due date terms. |
| [`samples/facturx_en16931_sample.xml`](samples/facturx_en16931_sample.xml) | Factur-X / ZUGFeRD (UN/CEFACT CII) | `urn:cen.eu:en16931:2017` | FR B2B invoice (`Exemple Studio SAS` → `Société Cliente Exemple SARL`), SIREN (`schemeID="0002"`), 20% VAT, French payment terms. |

---

## Core EN 16931 Business Terms Covered

| Term | Meaning | UBL 2.1 XPath | CII XPath |
| --- | --- | --- | --- |
| **BT-1** | Invoice Number | `cbc:ID` | `rsm:ExchangedDocument/ram:ID` |
| **BT-2** | Issue Date | `cbc:IssueDate` | `rsm:ExchangedDocument/ram:IssueDateTime/udt:DateTimeString` |
| **BT-3** | Type Code (`380` Invoice) | `cbc:InvoiceTypeCode` | `rsm:ExchangedDocument/ram:TypeCode` |
| **BT-5** | Currency Code | `cbc:DocumentCurrencyCode` | `.../ram:ApplicableHeaderTradeSettlement/ram:InvoiceCurrencyCode` |
| **BT-10** | Buyer Reference / Leitweg-ID | `cbc:BuyerReference` | `.../ram:ApplicableHeaderTradeAgreement/ram:BuyerReference` |
| **BT-24** | Specification ID | `cbc:CustomizationID` | `.../ram:GuidelineSpecifiedDocumentContextParameter/ram:ID` |
| **BT-27 / BT-31** | Seller Name & VAT ID | `cac:AccountingSupplierParty/...` | `.../ram:SellerTradeParty/...` |
| **BT-44** | Buyer Name | `cac:AccountingCustomerParty/...` | `.../ram:BuyerTradeParty/ram:Name` |
| **BG-22** | Document Totals | `cac:LegalMonetaryTotal` | `.../ram:SpecifiedTradeSettlementHeaderMonetarySummation` |

---

## Local Verification

Run the zero-dependency Python 3 syntax, field, and exact-decimal arithmetic validator:

```bash
python3 scripts/validate_xml_syntax.py
```

Expected output:

```text
[PASS] facturx_en16931_sample.xml (CII | ID=FX-2026-0108 | Lines=2 | Net=1500.00 | VAT=300.00 | Gross=1800.00 EUR)
[PASS] xrechnung_cii_sample.xml (CII | ID=XR-CII-2026-0042 | Lines=2 | Net=1100.00 | VAT=149.00 | Gross=1249.00 EUR)
[PASS] xrechnung_ubl_sample.xml (UBL 2.1 | ID=XR-UBL-2026-0001 | Lines=2 | Net=2000.00 | VAT=380.00 | Gross=2380.00 EUR)
```

---

## Validators & Local Viewing Tools

- **[KoSIT Validator](https://github.com/itplr-kosit/validator)** — Official German XML schema and Schematron validator for XRechnung.
- **[Mustangproject](https://github.com/ZUGFeRD/mustangproject)** — Open-source Java library and CLI for ZUGFeRD / Factur-X validation and PDF/A-3 attachment handling.
- **[veraPDF](https://github.com/veraPDF/veraPDF-library)** — Open-source PDF/A-3 conformance checker for hybrid e-invoices.
- **[FakturaGrid](https://fakturagrid.pages.dev/)** — Free, 100% local offline browser viewer for XRechnung, ZUGFeRD, and Factur-X XML/PDF invoices (no cloud uploads). Also available as an offline browser extension on the [Chrome Web Store](https://chromewebstore.google.com/detail/fakturagrid/dlpegnglfccenhlhkfmiffbbbmiecjcj) and [Firefox Add-ons](https://addons.mozilla.org/addon/fakturagrid/).

---

## Contributing

Pull requests adding minimal, PII-free synthetic fixtures (e.g., EN 16931 Credit Notes `381`, reverse-charge `AE` VAT categories, or Peppol BIS Billing 3.0 samples) are welcome. Please run `python3 scripts/validate_xml_syntax.py` before opening a PR.

## License

MIT License — see [`LICENSE`](LICENSE) for details.
