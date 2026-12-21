# CarePath

An AI-powered health record app. All data is synthetic. In the live demo it's called AI Powered Health Record App.

- Live: https://jf4.dev/carepath
- Repo: https://github.com/joeflack4/CarePath

## Features

- **Patient and admin sign-in:** a demo sign-in without passwords. The server checks every request, so a patient's session can
  only reach that patient's own data, and the admin can open any patient.
- **AI assistant over the health record:** answers questions about a patient's visits, labs and growth, with a chat history.
- **SMART on FHIR growth charts:** pediatric height, weight and BMI on CDC 2000 percentile curves, read from the app's own FHIR
  R4 server with OAuth 2.0 and PKCE, or from the public SMART sandbox.
- **HL7 v2 lab feed:** receives synthetic lab messages over MLLP, answers each one, and stores results as FHIR Observations with
  LOINC codes. New results appear on the patient's page as they arrive.

## How it's built

Python (FastAPI) and React, on one shared FHIR record. The same code runs as a single service on Google Cloud Run, or as
separate services with MongoDB on AWS EKS.

The growth chart and lab feed began as two standalone demos and are now part of CarePath.
