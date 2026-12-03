## Host-Info
- AWS EC2 Instance
- IP: given by Admin by request
- .pem-file is distributed by Admin if needed

## Conneting
Connect with ssh -/path to pem username@IP

## Interpreter
The host runs Python 3.9.25 and my laptop runs 3.13.5. The reporter uses
nothing newer than the older of the two, so both produce the same report. My
virtual environment is a folder on my laptop and does not travel; there is
nothing to install on the host, because the reporter imports only the standard
library.

## Protocol
- copy of host-report.txt made with scp (scp -i ~/.ssh/cloudbyte-ops.pem <file-to-send> ec2-user@<IP>:<path-on-the-host>)
- compared to laptop-report.txt
- entered the cloudbyte_report.py in to crontab and entered 0 7 * * * and let the stdout go to report.txt and stderr to cron-report.err
- also made sure to adjust timezone with CRON_TZ=Europe/Berlin on top of cron-file

## Leaving
enter exit into your shell


