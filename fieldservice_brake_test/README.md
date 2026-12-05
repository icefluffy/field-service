# Field Service - Remtest

Digital version of the RSN form FG04-01_03-03.01 "Remtestprotocol volgens VPI"
(Bremsprüfprotokoll, after VPI 07 Anhang 13).

## Use

- Add a dossier line of type **Remtest** (code RT) and link a work order.
- On the work order the technician taps **Fill in brake test** (orange while
  open, green when completed).
- The test is prefilled: wagon number, order, keeper marking, customer order
  reference, UIC code and brake inscription (both shared with the wagon), the
  technician, the 12 work items and 28 measurement rows. Nominal values,
  minimum and maximum are proposed from the previous brake test of the wagon.
- Work items: OK / Not OK; the (M) items may get "Not done (mobile)".
- Measurements: fill in only the rows the wagon has. Rows without a measured
  value are not printed. A value of 0 counts as empty. Values outside the
  minimum / maximum are shown in red.
- The final result is proposed. OK despite a deviation needs a reason.
- **Complete** locks the test; it then waits for validation.
- A user in the group **Brake test validator** (not the technician who
  performed the test) validates or rejects it. Only after validation the
  dossier line is done (passed / failed).
- **Correct** on a validated test makes a new, editable copy.

## Configuration

Field Service > Dossiers > Configuration:

- Brake test types
- Brake test work items (German and Dutch print texts, (M) flag)
- Brake test measurements (unit, nominal / fixed / free limits, tolerances)
- Brake test devices (name and serial number)
- Brake test print layouts

## Print

The RSN layout is bilingual German / Dutch like the paper form.
