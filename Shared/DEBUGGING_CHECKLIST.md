\# DEBUGGING\_CHECKLIST.md



\# AI-OS Debugging Checklist



\## Purpose



This document defines the standard debugging workflow for all AI-OS projects.



The objective is to identify root causes efficiently, minimize downtime, and maintain system stability while avoiding unnecessary changes.



\---



\# Debugging Principles



Always:



\* Find the root cause before applying fixes.

\* Prefer the smallest effective solution.

\* Preserve existing architecture.

\* Document recurring issues.

\* Verify every fix before considering the problem solved.



Never assume the first error message is the true cause.



\---



\# Standard Debugging Workflow



Follow this sequence:



1\. Understand the problem.

2\. Reproduce the issue.

3\. Collect logs.

4\. Analyze the root cause.

5\. Rank possible causes.

6\. Apply the minimal fix.

7\. Verify the result.

8\. Update documentation if necessary.



\---



\# Information to Collect



Before debugging, gather:



\* Error messages

\* Stack traces

\* Logs

\* Recent code changes

\* Configuration files

\* Environment information

\* Software versions

\* Docker status (if applicable)



\---



\# Root Cause Analysis



For every issue, determine:



Problem



Symptoms



Most Likely Cause



Alternative Causes



Confidence Level



Recommended Fix



Future Prevention



\---



\# Python Checklist



Verify:



\* Virtual environment

\* Installed packages

\* Python version

\* Import paths

\* Type errors

\* Syntax errors

\* File permissions

\* Configuration loading



Common Issues



\* Missing dependency

\* Incorrect import

\* Wrong file path

\* Invalid configuration

\* Environment mismatch



\---



\# Docker Checklist



Verify:



\* Container status

\* Image version

\* Mounted volumes

\* Environment variables

\* Network connectivity

\* Port mappings

\* Container logs

\* Restart policy



Common Issues



\* Container not running

\* Missing volume

\* Incorrect environment variables

\* Port conflicts



\---



\# Ollama Checklist



Verify:



\* Ollama service running

\* Model installed

\* Model path

\* API availability

\* Available memory

\* GPU/CPU compatibility



Common Issues



\* Missing model

\* Incorrect model name

\* Service stopped

\* Resource limitations



\---



\# n8n Checklist



Verify:



\* Workflow status

\* Trigger execution

\* Credentials

\* Connected services

\* Execution logs

\* Docker container

\* Environment variables



Common Issues



\* Invalid credentials

\* Failed trigger

\* Missing webhook

\* Workflow error



\---



\# FFmpeg Checklist



Verify:



\* FFmpeg installation

\* PATH configuration

\* Input file

\* Output path

\* Codec availability

\* Command syntax



Common Issues



\* Invalid codec

\* Missing file

\* Incorrect arguments

\* Permission denied



\---



\# Windows Checklist



Verify:



\* File permissions

\* Administrator privileges

\* Antivirus interference

\* Locked files

\* Available disk space

\* Environment variables

\* PATH configuration



\---



\# API Checklist



Verify:



\* API endpoint

\* Authentication

\* API key

\* Rate limits

\* Network connectivity

\* Request payload

\* Response codes



\---



\# Database Checklist



Verify:



\* Database connection

\* Credentials

\* File permissions

\* Table structure

\* Query syntax

\* Data integrity

\* Backups



\---



\# Logging Checklist



Confirm that logs include:



\* Timestamp

\* Severity level

\* Module name

\* Error details

\* Stack trace (when applicable)



Logs should provide enough information to reproduce and diagnose issues.



\---



\# Verification



After applying a fix:



\* Reproduce the original workflow.

\* Confirm the issue is resolved.

\* Ensure no new issues were introduced.

\* Review logs for unexpected behavior.

\* Update documentation if the fix changes system behavior.



\---



\# Lessons Learned



For recurring issues, document:



\* Root cause

\* Resolution

\* Prevention strategy

\* Related documentation

\* Date of resolution



Store recurring solutions in AI-OS so they can be reused across all future projects.



\---



\# Continuous Improvement



Every resolved issue should improve the AI-OS knowledge base.



The objective is to reduce repeated mistakes, accelerate troubleshooting, and build a reliable library of proven solutions over time.



