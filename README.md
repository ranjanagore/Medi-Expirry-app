# MediCheck — Flask Medicine Information & Expiry Assistant

A lightweight educational prototype using Python Flask, Pillow, SQLite, HTML and CSS. It runs in **GitHub Codespaces** and does not use Streamlit.

## Safety and scope

- Matches a user-entered medicine name against a small demonstration catalogue.
- Checks a manually entered expiry date.
- Accepts a medicine package photo and reports basic image readability properties.
- Saves user-submitted concerns to a local SQLite database.
- **Does not determine whether a medicine is genuine or fake.**
- Does not verify batch numbers with manufacturers, OCR the expiry date, recommend doses, diagnose, or determine whether a medicine is suitable for an individual.
- Catalogue entries are educational examples, not a validated national medicine registry.

A photograph or packaging appearance alone cannot reliably establish authenticity. Ask a registered pharmacist to verify batch details with the manufacturer or authorised distributor. Do not take, stop or change medicine based on this app.

## Project structure

```text
medicheck/
├── app.py
├── train.py
├── evaluate.py
├── requirements.txt
├── medicines.json
├── README.md
├── templates/
│   ├── index.html
│   └── result.html
├── static/
│   └── style.css
└── uploads/
```

The app creates `medicheck.db` and the `uploads/` folder automatically.

## Run in GitHub Codespaces

1. Upload the complete project structure to a GitHub repository.
2. Open **Code → Codespaces → Create codespace on main**.
3. In the Codespaces terminal, install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start Flask:

   ```bash
   python app.py
   ```

5. Open the **Ports** tab. Open port `5000` in the browser. Keep it Private unless you intentionally want to share the demo.
6. The app is running in your Codespace.

GitHub Codespaces availability and usage are subject to account quotas and current GitHub plan limits. **GitHub Pages cannot run Flask/Python**; Pages only hosts static files. Use Codespaces to execute this Python application.

## Train and evaluate the educational demo model

```bash
python train.py
python evaluate.py
```

These scripts train/evaluate a toy image-readability classifier from synthetic numerical features. The model is not used to identify counterfeit medicine and its metrics are not evidence of real-world performance.

## Catalogue

`medicines.json` contains 55 demonstration entries. Some are clearly labelled demo variants to illustrate catalogue matching. Verify medicine descriptions against authoritative sources and pharmacist review before any real deployment.

## Production work still required

- Integrate an authorised medicine registry and manufacturer batch-verification service.
- Add authentication, consent, retention/deletion policies and secure image storage.
- Add malware scanning, HTTPS, rate limiting and production WSGI hosting.
- Have all medicine content reviewed by qualified pharmacists.
- Do not implement patient-specific dosage advice without a regulated clinical workflow and verified product-specific prescribing information.

## Disclaimer

Student/hackathon prototype only. It is not a medical device, pharmacy service or official drug verification service. For a suspicious package, do not use it until a registered pharmacist or appropriate authority verifies it. For urgent symptoms, seek medical care.
