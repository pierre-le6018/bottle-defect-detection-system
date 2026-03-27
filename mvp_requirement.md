# Take-Home Assignment: Requirement & Verification Agents for Bottle Defect Detection

## Overview

In this assignment, you will design and implement a simple **AI-native requirement analysis workflow** for a bottle defect detection project.

You will be provided with a **project requirement document** describing:

- project context
- inspection target
- description of normal samples
- defect types
- expected system outputs

Your task is to build an MVP system consisting of two agents:

1. **Requirement Agent**  
   Reads the requirement document, understands the project, identifies what is clearly defined and what is unclear or missing, and produces a refined requirement specification in markdown.

2. **Verification Agent**  
   Reviews the markdown produced by the Requirement Agent and evaluates whether it is accurate, complete, and grounded in the original document.

The goal is to demonstrate how agents can help transform raw requirement documentation into a **clean, reliable specification that downstream teams or systems can use**.

---

# What You Need to Do

## 1. Explain Your Understanding

Begin by explaining your understanding of the project based on the provided document.

In a short write-up, describe:

- what the project is trying to achieve
- what problem the system is solving
- what the document already defines clearly
- what important information appears incomplete, ambiguous, or missing

This section should show that you can **read requirement documents critically**, rather than simply summarizing them.

---

## 2. Design the MVP System

Design a simple MVP consisting of two agents:

### Requirement Agent

The Requirement Agent should:

- take the requirement document as input
- extract key project information
- analyze the requirement content
- identify missing or ambiguous parts
- produce a refined and structured requirement specification in markdown

### Verification Agent

The Verification Agent should:

- read the original requirement document
- read the markdown produced by the Requirement Agent
- evaluate whether the output is reliable and grounded in the source document
- identify potential issues such as:
  - missing key information
  - unsupported assumptions
  - possible hallucinated details
  - inconsistencies between the source document and the generated specification

The Verification Agent should produce a **simple verification report** summarizing its findings.

---

## 3. Provide an Agent Workflow Diagram

Provide a diagram that illustrates how your agents work together.

The diagram should show:

- document input
- requirement extraction
- requirement refinement
- markdown generation
- verification and review

You may use tools such as:

- Mermaid
- draw.io
- Excalidraw
- or any other clear diagram format.

---

## 4. Define the Tech Stack

Clearly explain the technologies you would use to build the MVP.

Your answer should include items such as:

- programming language
- framework or orchestration library
- document parsing approach
- LLM or model interface
- output format and storage

Choose a stack that is **simple, practical, and realistic for an MVP**.

---

## 5. Build the MVP

Implement both agents from scratch.

Your system should be able to:

1. Read the provided requirement document
2. Generate a refined markdown requirement specification
3. Run the Verification Agent on that output
4. Produce a verification report

---

## 6. Demonstrate the System

Run your system on the provided project requirement document and show:

- the extracted understanding
- the refined markdown produced by the Requirement Agent
- the verification report produced by the Verification Agent

---

# Expected Outputs

Your system should produce two outputs:

### 1. Refined Requirement Specification

A structured markdown document containing the refined project requirements.

This document should be clear, organized, and useful for downstream development.

### 2. Verification Report

A short report evaluating the quality of the generated specification, including:

- coverage of key information from the source document
- potential missing requirements
- possible hallucinated or unsupported details
- general quality assessment of the final specification

---

# Deliverables

Please submit the following:

1. **Project understanding note**
2. **MVP design overview**
3. **Agent workflow diagram**
4. **Tech stack description**
5. **Source code**
6. **Example run on the provided document**
7. **Final generated markdown requirement specification**
8. **Verification report**

---

# Notes

- Focus only on the **Requirement Agent** and **Verification Agent**
- Do not build the vision model
- Keep the design simple and practical
- Prioritize clear reasoning over unnecessary complexity 

A strong solution should demonstrate the ability to:

- interpret requirement documents critically
- design practical agent workflows
- detect missing or unsupported requirements
- produce clean and structured documentation suitable for downstream work