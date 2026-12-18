#!/usr/bin/env python3
"""
Validate XML well-formedness, core EN 16931 business terms, and arithmetic
consistency for all European e-invoice fixtures in samples/.

Supports:
  - OASIS UBL 2.1 Invoice (XRechnung UBL)
  - UN/CEFACT CrossIndustryInvoice (XRechnung CII, Factur-X / ZUGFeRD EN 16931)

Zero third-party dependencies (Python 3.8+ standard library only).
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT_DIR / "samples"

UBL_NS = {
    "ubl": "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2",
    "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
    "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
}

CII_NS = {
    "rsm": "urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100",
    "ram": "urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100",
    "udt": "urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100",
}


def _text(root: ET.Element, xpath: str, ns: dict[str, str]) -> str:
    el = root.find(xpath, ns)
    return el.text.strip() if el is not None and el.text else ""


def _dec(val: str, label: str, errors: list[str]) -> Decimal:
    try:
        return Decimal(val)
    except (InvalidOperation, ValueError):
        errors.append(f"Invalid decimal value for {label}: {val!r}")
        return Decimal("0.00")


def validate_ubl(root: ET.Element) -> tuple[str, list[str]]:
    errors: list[str] = []
    required = {
        "BT-24 CustomizationID": "cbc:CustomizationID",
        "BT-1 Invoice ID": "cbc:ID",
        "BT-2 IssueDate": "cbc:IssueDate",
        "BT-3 InvoiceTypeCode": "cbc:InvoiceTypeCode",
        "BT-5 CurrencyCode": "cbc:DocumentCurrencyCode",
        "BT-27 Seller Name": "cac:AccountingSupplierParty/cac:Party/cac:PartyLegalEntity/cbc:RegistrationName",
        "BT-31 Seller VAT": "cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cbc:CompanyID",
        "BT-44 Buyer Name": "cac:AccountingCustomerParty/cac:Party/cac:PartyLegalEntity/cbc:RegistrationName",
    }
    for label, path in required.items():
        if not _text(root, path, UBL_NS):
            errors.append(f"Missing {label} ({path})")

    lines = root.findall("cac:InvoiceLine", UBL_NS)
    if not lines:
        errors.append("Missing BG-25 InvoiceLine entries")

    line_sum = Decimal("0.00")
    for idx, line in enumerate(lines, start=1):
        amt = _dec(_text(line, "cbc:LineExtensionAmount", UBL_NS), f"Line {idx} amount", errors)
        line_sum += amt

    tax_subtotals = root.findall("cac:TaxTotal/cac:TaxSubtotal", UBL_NS)
    tax_sub_sum = Decimal("0.00")
    for idx, sub in enumerate(tax_subtotals, start=1):
        tax_sub_sum += _dec(_text(sub, "cbc:TaxAmount", UBL_NS), f"TaxSubtotal {idx}", errors)

    tax_total = _dec(_text(root, "cac:TaxTotal/cbc:TaxAmount", UBL_NS), "TaxTotal", errors)
    tax_excl = _dec(_text(root, "cac:LegalMonetaryTotal/cbc:TaxExclusiveAmount", UBL_NS), "TaxExclusiveAmount", errors)
    tax_incl = _dec(_text(root, "cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount", UBL_NS), "TaxInclusiveAmount", errors)
    payable = _dec(_text(root, "cac:LegalMonetaryTotal/cbc:PayableAmount", UBL_NS), "PayableAmount", errors)

    if line_sum != tax_excl:
        errors.append(f"Sum of lines ({line_sum}) != TaxExclusiveAmount ({tax_excl})")
    if tax_sub_sum != tax_total:
        errors.append(f"Sum of TaxSubtotals ({tax_sub_sum}) != TaxTotal ({tax_total})")
    if tax_excl + tax_total != tax_incl:
        errors.append(f"TaxExclusive ({tax_excl}) + TaxTotal ({tax_total}) != TaxInclusive ({tax_incl})")
    if payable != tax_incl:
        errors.append(f"PayableAmount ({payable}) != TaxInclusiveAmount ({tax_incl})")

    summary = (
        f"UBL 2.1 | ID={_text(root, 'cbc:ID', UBL_NS)} | "
        f"Lines={len(lines)} | Net={tax_excl} | VAT={tax_total} | Gross={payable} {_text(root, 'cbc:DocumentCurrencyCode', UBL_NS)}"
    )
    return summary, errors


def validate_cii(root: ET.Element) -> tuple[str, list[str]]:
    errors: list[str] = []
    required = {
        "BT-24 GuidelineID": "rsm:ExchangedDocumentContext/ram:GuidelineSpecifiedDocumentContextParameter/ram:ID",
        "BT-1 Invoice ID": "rsm:ExchangedDocument/ram:ID",
        "BT-3 TypeCode": "rsm:ExchangedDocument/ram:TypeCode",
        "BT-2 IssueDateTime": "rsm:ExchangedDocument/ram:IssueDateTime/udt:DateTimeString",
        "BT-5 CurrencyCode": "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeSettlement/ram:InvoiceCurrencyCode",
        "BT-27 Seller Name": "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeAgreement/ram:SellerTradeParty/ram:Name",
        "BT-31 Seller VAT": "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeAgreement/ram:SellerTradeParty/ram:SpecifiedTaxRegistration/ram:ID",
        "BT-44 Buyer Name": "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeAgreement/ram:BuyerTradeParty/ram:Name",
    }
    for label, path in required.items():
        if not _text(root, path, CII_NS):
            errors.append(f"Missing {label} ({path})")

    lines = root.findall("rsm:SupplyChainTradeTransaction/ram:IncludedSupplyChainTradeLineItem", CII_NS)
    if not lines:
        errors.append("Missing BG-25 IncludedSupplyChainTradeLineItem entries")

    line_sum = Decimal("0.00")
    for idx, line in enumerate(lines, start=1):
        amt_str = _text(
            line,
            "ram:SpecifiedLineTradeSettlement/ram:SpecifiedTradeSettlementLineMonetarySummation/ram:LineTotalAmount",
            CII_NS,
        )
        line_sum += _dec(amt_str, f"Line {idx} LineTotalAmount", errors)

    taxes = root.findall(
        "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeSettlement/ram:ApplicableTradeTax",
        CII_NS,
    )
    tax_calc_sum = Decimal("0.00")
    for idx, tax in enumerate(taxes, start=1):
        tax_calc_sum += _dec(_text(tax, "ram:CalculatedAmount", CII_NS), f"ApplicableTradeTax {idx}", errors)

    summation = "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeSettlement/ram:SpecifiedTradeSettlementHeaderMonetarySummation"
    tax_basis = _dec(_text(root, f"{summation}/ram:TaxBasisTotalAmount", CII_NS), "TaxBasisTotalAmount", errors)
    tax_total = _dec(_text(root, f"{summation}/ram:TaxTotalAmount", CII_NS), "TaxTotalAmount", errors)
    grand_total = _dec(_text(root, f"{summation}/ram:GrandTotalAmount", CII_NS), "GrandTotalAmount", errors)
    payable = _dec(_text(root, f"{summation}/ram:DuePayableAmount", CII_NS), "DuePayableAmount", errors)

    if line_sum != tax_basis:
        errors.append(f"Sum of lines ({line_sum}) != TaxBasisTotalAmount ({tax_basis})")
    if tax_calc_sum != tax_total:
        errors.append(f"Sum of ApplicableTradeTax ({tax_calc_sum}) != TaxTotalAmount ({tax_total})")
    if tax_basis + tax_total != grand_total:
        errors.append(f"TaxBasis ({tax_basis}) + TaxTotal ({tax_total}) != GrandTotal ({grand_total})")
    if payable != grand_total:
        errors.append(f"DuePayableAmount ({payable}) != GrandTotalAmount ({grand_total})")

    inv_id = _text(root, "rsm:ExchangedDocument/ram:ID", CII_NS)
    curr = _text(root, "rsm:SupplyChainTradeTransaction/ram:ApplicableHeaderTradeSettlement/ram:InvoiceCurrencyCode", CII_NS)
    summary = f"CII | ID={inv_id} | Lines={len(lines)} | Net={tax_basis} | VAT={tax_total} | Gross={payable} {curr}"
    return summary, errors


def main() -> int:
    xml_files = sorted(SAMPLES_DIR.glob("*.xml"))
    if not xml_files:
        print(f"[FAIL] No XML files found in {SAMPLES_DIR}")
        return 1

    failed = False
    for xml_path in xml_files:
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
        except ET.ParseError as exc:
            print(f"[FAIL] {xml_path.name}: XML parse error: {exc}")
            failed = True
            continue

        if root.tag == f"{{{UBL_NS['ubl']}}}Invoice":
            summary, errors = validate_ubl(root)
        elif root.tag == f"{{{CII_NS['rsm']}}}CrossIndustryInvoice":
            summary, errors = validate_cii(root)
        else:
            summary, errors = "Unknown", [f"Unsupported root element: {root.tag}"]

        if errors:
            print(f"[FAIL] {xml_path.name} ({summary})")
            for err in errors:
                print(f"  - {err}")
            failed = True
        else:
            print(f"[PASS] {xml_path.name} ({summary})")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
