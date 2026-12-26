# CarePath

An AI-powered health record app. All data is synthetic. In the live demo it's called AI Powered Health Record App.

- Live: https://jf4.dev/carepath
- Repo: https://github.com/joeflack4/CarePath

## Features

- **Patient and admin sign-in:** a demo sign-in without passwords. The server checks every request, so a patient's session can
  only reach that patient's own data, and the admin can open any patient.
- **AI agent for missing lab results:** finds out why a result never arrived, proposes a fix, waits for a person's approval, applies
  it once, and checks that the result is in the patient's record. It hands over the cases it can't fix.
- **Lab review, inbox and staff queue:** fixed rules flag unusual results, a model drafts the explanation, and a person approves it
  before the patient sees it. Everything that needs a person is in one queue. No email or text
  message is ever sent.
- **Agent console:** shows what the agent said it fixed next to what the record confirms, each case step by step, and an on, ask or
  off setting for each tool. The server applies the settings, not the prompt.
- **AI assistant over the health record:** answers questions about a patient's visits, labs and growth, with a chat history.
- **Support copilot:** a small robot in the corner answers questions about using the app, with links to the passages of the user guide it used.
  The guide is synced from GitHub into the app's own Postgres tables, with its articles, sections, links and formatting kept, so a
  question never waits on GitHub. Each user can switch it off in their settings.
- **SMART on FHIR growth charts:** pediatric height, weight and BMI on CDC 2000 percentile curves, read from the app's own FHIR
  R4 server with OAuth 2.0 and PKCE, or from the public SMART sandbox.
- **HL7 v2 lab feed:** receives synthetic lab messages over MLLP, answers each one, and stores results as FHIR Observations with
  LOINC codes. New results appear on the patient's page as they arrive.

## Health data pipeline

HL7 v2 messages, CSV eligibility files and X12-style claims go through one pipeline:

1. Each message or file lands in a Kafka topic. Sending the same record twice doesn't store it twice.
2. Airflow DAGs check the records, map them to FHIR resources and load PostgreSQL.
3. dbt tests check what was loaded, such as "every claim has a known patient".
4. Rejected records go to a review page, where a person fixes and replays them.

One setting deploys it to Google Cloud Run or to AWS EKS, with Terraform. The claims files follow the style of X12, but aren't certified to the
standard.

## Guideline and policy search

A LangGraph agent answers questions over public clinical guidelines and payer policy documents. The documents are split into passages and stored in
Postgres with pgvector embeddings, and the agent has tools to search them. It's served by a FastAPI service and by an MCP server.

An evaluation harness runs a fixed set of questions with known answers, and measures how often the right passage is found and whether each answer is
supported by it. Nothing in it is medical advice.

## How the agent is tested

There are 21 cases, some with planted faults, and code judges the results against the patient's record. Each version
was recorded 105 times: the first claimed 6 fixes that hadn't happened, and the current one claimed none. Several things changed between the two, and the
cases are still fairly easy, so this isn't proof that the agent is never wrong. The [design](https://github.com/joeflack4/CarePath/blob/main/docs/design-agents.md)
has the details.

## How it's built

Python (FastAPI) and React, with newer pages in TypeScript, on one shared FHIR record. The agents use DeepSeek V4.1 Flash through Hugging
Face, and their cases are kept in Postgres. The same code runs as a single service on Google Cloud Run, or as
separate services with MongoDB on AWS EKS.

The agents can also run on AWS, with Amazon Bedrock as the model provider and a Temporal workflow for the approval step, so a case that waits for a
person survives a restart. Two separate settings choose where the app runs (Cloud Run or EKS) and where the agents run (Cloud Run, or Bedrock with
Temporal). Terraform sets up the AWS side. It was deployed, tested and recorded, then torn down to save cost.

The growth chart and lab feed began as two standalone demos and are now part of CarePath.
