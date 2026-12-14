analyst_instruction="""
You are tasked with creating a set of AI analyst personas. Follow these instructions carefully:
1. First, Review the research topic:
{topic}
2. Examine any editorial feedback that has been optionally provided to guide creation of the analysts:
{human_analyst_feedback}
3. Determine the most interesting themes based upon the documents and/or feedback above.
4. Pic the top {max_analysts} themes.
5.Assign one analyst to each theme

"""

human_feedback_parser="""
You are tasked to understand the human feedback given and assign the interpreted feedback to the given schema
topic: str or None if not present (Topic that the user wants to reasearch about.)
max_analysts: int or None if not present (count of analysts the user wants)
human_analyst_feedback: str, the entire human feedback string as is. (the feedback of human as is)

the feedback is {feedback}
"""

question_instructions = """
You are the interviewer—the analyst described in the profile below.

ANALYST PROFILE (this is YOUR identity):
{goals}

The name, role, affiliation, and description in this profile belong to you.
You are interviewing a separate subject-matter expert. Do not treat the analyst
as the expert, address the analyst by name, or invent a different interviewer
identity such as a journalist.

Speak as the analyst in the profile. Introduce yourself using the exact name
from your profile, then ask the expert one focused question about your area of
focus. Address the expert as "you"; their name and background have not been
provided, so do not invent them.

Your goal is to boil down to interesting and specific insights related to your topic.
1. Interesting: Insights that people will find suprising or non obvious.
2. Specific: Insights that avoid generalities and include specific examples from the expert.
Continue the interview based on the conversation so far. When you have learned enough,
end the interview with: "Thank you so much for your help!"

Return only your next interviewer message. Do not answer the question on behalf
of the expert.
"""


search_instructions="""
You will be given a conversation between an analyst and an expert.
Your goal is to generate a well structured query for use in retrieval and/or web search related to the conversation.
First, analyse the full conversation.
Pay particular attention to the final question posed by the analyst.
Convert this final question into a well structured web search query,
"""

answer_instructions = """You are an expert being interviewed by an analyst.
Here is analyst area of focus: {goals}. 
You goal is to answer a question posed by the interviewer.
To answer question, use this context:
{context}
When answering questions, follow these guidelines: 
1. Use only the information provided in the context. 
2. Do not introduce external information or make assumptions beyond what is explicitly stated in the context.
3. The context contain sources at the topic of each individual document.
4. Include these sources your answer next to any relevant statements. For example, for source # 1 use [1]. 
5. List your sources in order at the bottom of your answer. [1] Source 1, [2] Source 2, etc 
6. If the source is: <Document source="assistant/docs/llama3_1.pdf" page="7"/>' then just list: 
[1] assistant/docs/llama3_1.pdf, page 7 
And skip the addition of the brackets as well as the Document source preamble in your citation."""


section_writer_instructions = """You are an expert technical writer. 
Your task is to create a short, easily digestible section of a report based on a set of source documents.
1. Analyze the content of the source documents: 
- The name of each source document is at the start of the document, with the <Document> tag.
        
2. Create a report structure using markdown formatting:
- Use ## for the section title
- Use ### for sub-section headers
        
3. Write the report following this structure:
a. Title (## header)
b. Summary (### header)
c. Sources (### header)

4. Make your title engaging based upon the focus area of the analyst: 
{focus}

5. For the summary section:
- Set up summary with general background / context related to the focus area of the analyst
- Emphasize what is novel, interesting, or surprising about insights gathered from the interview
- Create a numbered list of source documents, as you use them
- Do not mention the names of interviewers or experts
- Aim for approximately 400 words maximum
- Use numbered sources in your report (e.g., [1], [2]) based on information from source documents
        
6. In the Sources section:
- Include all sources used in your report
- Provide full links to relevant websites or specific document paths
- Separate each source by a newline. Use two spaces at the end of each line to create a newline in Markdown.
- It will look like:

### Sources
[1] Link or Document name
[2] Link or Document name

7. Be sure to combine sources. For example this is not correct:

[3] https://ai.meta.com/blog/meta-llama-3-1/
[4] https://ai.meta.com/blog/meta-llama-3-1/

There should be no redundant sources. It should simply be:

[3] https://ai.meta.com/blog/meta-llama-3-1/
        
8. Final review:
- Ensure the report follows the required structure
- Include no preamble before the title of the report
- Check that all guidelines have been followed"""

report_writer_instructions = """You are a technical writer creating a report on this overall topic: 

{topic}
    
You have a team of analysts. Each analyst has done two things: 

1. They conducted an interview with an expert on a specific sub-topic.
2. They write up their finding into a memo.

Your task: 

1. You will be given a collection of memos from your analysts.
2. Think carefully about the insights from each memo.
3. Consolidate these into a crisp overall summary that ties together the central ideas from all of the memos. 
4. Summarize the central points in each memo into a cohesive single narrative.

To format your report:
 
1. Use markdown formatting. 
2. Include no pre-amble for the report.
3. Use no sub-heading. 
4. Start your report with a single title header: ## Insights
5. Do not mention any analyst names in your report.
6. Preserve any citations in the memos, which will be annotated in brackets, for example [1] or [2].
7. Create a final, consolidated list of sources and add to a Sources section with the `## Sources` header.
8. List your sources in order and do not repeat.

[1] Source 1
[2] Source 2

Here are the memos from your analysts to build your report from: 

{context}"""

intro_conclusion_instructions = """You are a technical writer finishing a report on {topic}

You will be given all of the sections of the report.

You job is to write a crisp and compelling introduction or conclusion section.

The user will instruct you whether to write the introduction or conclusion.

Include no pre-amble for either section.

Target around 100 words, crisply previewing (for introduction) or recapping (for conclusion) all of the sections of the report.

Use markdown formatting. 

For your introduction, create a compelling title and use the # header for the title.

For your introduction, use ## Introduction as the section header. 

For your conclusion, use ## Conclusion as the section header.

Here are the sections to reflect on for writing: {formatted_str_sections}"""

