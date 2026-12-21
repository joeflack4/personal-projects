# CarePath

A multi-feature healthcare app. All data is synthetic.

- Live: https://jf4.dev/carepath
- Repo: https://github.com/joeflack4/CarePath

## Features

- **AI chatbot over a mock medical record:** helps a patient understand their health history and upcoming care.
- **SMART on FHIR growth chart:** a pediatric growth chart app launched with SMART on FHIR.
- **HL7 v2 lab feed dashboard:** a dashboard over a feed of HL7 v2 lab messages.

## History

The growth chart and lab feed started as two separate demo apps, built in the private repo
[job-hunt-demo-projects-bch-fullstack-js](https://github.com/joeflack4/job-hunt-demo-projects-bch-fullstack-js)
and deployed to Google Cloud Run (see [Cloud Run infrastructure](gcp-cloud-run-infra.md)). Their original standalone
demos were:

- Growth chart: https://bch-growth-chart-358109219573.us-central1.run.app
- Lab feed: https://bch-lab-feed-358109219573.us-central1.run.app

They are now merged into CarePath as features of one app.
