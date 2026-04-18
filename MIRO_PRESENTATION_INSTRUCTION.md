## Miro MCP Mock Integration Instruction (Reuse Tomorrow)

Use this exact instruction:

```text
Using the MCP plugin for Miro, send these 3 mocked data files to the same board and place them in the frame EPD-Docs:
[INSERT YOUR FULL URL FOR THE MIRO BOARD HERE]

Files:
- crewai/crew-test/epd-researcher/epd_researcher/knowledge/salesforce_opportunity.json
- crewai/crew-test/epd-researcher/epd_researcher/knowledge/sentiment_analysis.txt
- crewai/crew-test/epd-researcher/epd_researcher/knowledge/snowflake_kpi_q3.md

Create one Miro document per file and make citations visible for references.
Preserve existing inline citations like [cite: 10] and add a clear "Citations" section with the source file path in each document.
```

## Execution Guardrail (Important)

Before creating documents, **always** re-run `context_explore` on the board and resolve the current frame ID for `EPD-Docs` by title.  
Do **not** reuse old `moveToWidget` frame IDs from previous runs, because frame IDs change when frames are recreated.

Only after confirming the current `EPD-Docs` frame ID, run `doc_create` using:

- `miro_url`: board URL with `?moveToWidget=<current_epd_docs_frame_id>`
- one document per source file
- visible inline citations and a `Citations` section with the source file path

## Expected Result

- 3 new documents created inside the `EPD-Docs` frame
- each document contains:
  - transformed content from one source file
  - visible citation markers
  - a citation block listing the source file path
