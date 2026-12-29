# VizPilot: how it was built

*December 24, 2026*

VizPilot is a web app for exploring a dataset with charts. You upload a file, see which charts suit it, and shape a chart by
clicking or by asking an AI assistant. Joe Flack wrote the brief. Claude, working as a coordinator with several helper agents,
designed, built and deployed the first version on December 23, 2026. The first live sign-up test ran about half an hour after the
work started. This page was also written by Claude, from the code and the session's own records.

**Try it:** https://jf4.dev/vizpilot (the first visit after a quiet spell takes 5 to 10 seconds). The code is at [jiggie-labs/vizpilot](https://github.com/jiggie-labs/vizpilot).

- [What the brief asked for](#what-the-brief-asked-for)
- [How it works](#how-it-works)
- [Treelike](#treelike): what came from Sigfried Gold's TreeLike, and how, given that it has no licence
- [Liberties the agents took](#liberties-the-agents-took)
- [What isn't done](#what-isnt-done)

![A Treelike chart of 196 countries, nested by continent and government form](img/treelike.png)

## What the brief asked for

The brief was a page of rough notes. In short:

- **Charts:** Sigfried Gold's TreeLike first, "the most complex one for right now", brushed up with axis labels and made easier to
  understand. Then about 20 standard charts.
- **Data:** people upload their own datasets and see which charts are good candidates. Some sample datasets come with the app. Not
  for big data: about 20 columns and 50,000 rows.
- **An assistant that explains and acts:** it should answer "how would I use this visualization to do x, or why?". It should also
  group, sort and so on, with the chart updating "just as if the user had made the click(s) themselves".
- **A library for the agent:** a separate piece of code that helps an agent understand visualizations.
- **Saved work:** charts, their settings and the chat are kept on the server. History is one chain: you can step back, but if you then
  change something, the later steps are gone. No branches.
- **Shared examples:** ready-made charts with a mock conversation and a history of what each step changed.
- **Layout:** a chat panel that slides over from the right, about two thirds of the screen wide.
- **Accounts:** email sign-up for now, with work started on Google and GitHub sign-in.
- **Setup:** several services on Google Cloud Run, a Neon Postgres database, and the agent running through MultiPaaS, Joe's existing
  agent service.

Joe also told the agents to do as much as they could without asking, deploy it, and leave polish and security for afterwards.

One feature came later, at Joe's request: publishing a chart to a public link, with everything private by default.

## How it works

```mermaid
flowchart TB
    browser["<b>Browser</b><br/>React app<br/>D3 and Observable Plot draw the charts"]

    subgraph run["Google Cloud Run"]
        direction TB
        app["<b>VizPilot server</b><br/>TypeScript on Node.js (Express)<br/>accounts, datasets, charts, history, chat"]
        agents["<b>Agent service</b><br/>Python: VizPilot's own copy of MultiPaaS<br/>runs the model, applies limits"]
    end

    subgraph neon["Neon (hosted Postgres)"]
        appdb[("App database<br/>users, datasets,<br/>charts, steps, chats")]
        agentdb[("Agent database<br/>agent runs")]
    end

    model["<b>Language model</b><br/>DeepSeek, through Hugging Face"]

    browser <-->|"pages, data, changes"| app
    app <--> appdb
    app -->|"1. question"| agents
    agents <-->|"2. what to do next"| model
    agents -->|"3. use a tool, such as change_chart"| app
    agents <--> agentdb
```

GitHub Actions tests each change and deploys both services.

The app's server is TypeScript, not Python. Only the agent service is Python. TypeScript was chosen so that the server and the browser
could share one chart library, **vizkit**.

**The main idea is that a chart is data.** Its whole configuration (chart type, columns, grouping, sorting, filters) is one small
object. The only way to change it is through a fixed list of actions, such as "group by this column" or "keep the top 10".

- A click sends an action. The assistant's `change_chart` tool sends the same actions, checked by the same code. That is what makes
  the assistant's change the same as a click, and why you can undo it the same way.
- Every change is saved as a step, which gives you the history.
- vizkit also describes charts in words: how to read each type, what it's good for, and what the current one shows. The assistant
  works from those descriptions. It never sees a picture of the chart.
- The assistant can only reach the chart you're asking about. If the agent service is down, a simple rule-based assistant answers.

![The assistant panel, open over a chart, with a button for the step it made](img/assistant.png)

*This conversation is one of the ready-made examples, written in advance.*

## Treelike

### Where it comes from

[TreeLike](https://sigfried.github.io/blog/treelike/) is Sigfried Gold's 2013 tool for getting a quick feel for a table of data
([source](https://github.com/Sigfried/treelike), [his screenshot](https://github.com/Sigfried/treelike/blob/gh-pages/treelike_screenshot.png)).
You pick columns and put them in an order, and it nests them into a tree, so you can see how the values of one column divide up
the values of another. Reorder the columns and you get a different view of the same data.

That idea is his, and it's the heart of the version in VizPilot.

### What we took, and what we changed

| In Sigfried's TreeLike | In VizPilot |
|---|---|
| Columns nested into a left-to-right tree, one tree column for each data column | The same |
| Each node is a value with its record count, and a small pie showing its share of all records | The same. The pie can also show its share of the parent |
| A bar behind each last-level value, for its size | The same idea, drawn beside the name |
| A sidebar with every column and a small bar chart of its values | The same idea, redrawn |
| Add, remove and reorder columns; click a node to fold it | The same. Each is also a step you can undo, and something the assistant can do |
| Tree columns are named only in the sidebar | A header above each tree column gives its name and number of values. These are the "axis labels" the brief asked for |
| Nothing explains the pie or the bar | A legend explains the pie, bar, line width, number and colour |
| Lines all have the same width | Line width shows the share |
| Line colour only marks the two sides when you compare values | Each first-level value has a colour, carried down its branch |
| Every value is drawn | Long lists end in "+12 more", which you can open |
| Counts records | Can also add up or average a number column, such as population |
| No zoom | Zoom, pan and "Fit" |

**Not carried over:** his *merge* view, which shows many-to-many links between two columns in both directions, and his *compare* mode,
which shows the difference between two values. His statistics panel and his way of picking values to hide aren't there either, though
VizPilot has its own filters. Merge and compare are the most distinctive parts, and they're on the to-do list.

### How it got from his page into our code

The TreeLike repo has no licence. Without one, the default is that the author keeps all rights: people can read the code on GitHub, but
nobody has been given permission to reuse it. Copyright generally covers the code itself, not the idea of a chart that works a certain way.
(That's our understanding, not legal advice.) So the agents rewrote it from a description instead of porting it:

1. **One agent read the original.** It read Sigfried's blog post, README, demo page and most of the source code, and wrote a report in
   plain words: what the chart shows, what each control does, what's hard to understand, and that there's no licence.
2. **The coordinator turned that into a short spec:** what to keep and what to add, close to the table above.
3. **Other agents wrote the code from the spec.** The one that drew the chart was told not to copy any code, and that it could read the
   blog post for the idea. The session's records show that none of the agents that wrote VizPilot's code opened his page or source.

The code is also built differently. His is JavaScript with jQuery and an early version of D3, and it uses his own grouping library. Ours is
TypeScript with React and D3 version 7. The grouping happens in vizkit, which all the charts share.

**The check.** While writing this page, we compared our Treelike code, and the shared code behind it, with his main script, grouping
library, stylesheet and demo page. The longest piece they have in common is part of one line,
`.append('rect').attr('class', 'bar').attr(`, which is a common way to add a rectangle in D3.

**The data.** His demo uses MySQL's "world" sample. An agent downloaded his copy to look at it, but we couldn't confirm its licence, so
VizPilot doesn't include it. The countries and cities come from the CIA World Factbook and GeoNames.

**What we can't claim:**

- This wasn't a strict "clean room". The report had some details from his code, such as the size of the circles, and the coordinator
  read it. Our circles are the same size (a radius of 8 pixels). The instructions we gave for drawing the chart didn't mention a size.
- AI models learn from a lot of public code. We can't rule out that his was part of it.

**Credit.** VizPilot's README credits Sigfried and links to his post. The app itself doesn't yet, and it should.

### Questions for Sigfried

1. Are you happy with this version existing, and with how it's credited?
2. Would you add a licence to TreeLike? Your later library [Supergroup](https://github.com/Sigfried/supergroup) has an MIT licence. With
   one like that, we could build on your real merge and compare code instead of imitating it.
3. What did we get wrong, or lose, about how TreeLike is meant to be used?

## Liberties the agents took

These weren't in the brief, or it left them open:

- **The name.** "VizPilot" is a placeholder.
- **TypeScript everywhere** except the agent service, so that one chart library could serve both sides.
- **Two drawing libraries.** Observable Plot draws the ordinary charts with axes. D3 draws Treelike, pies, the treemap, the sunburst and
  the radar chart.
- **Rewriting Treelike instead of porting it,** because of the licence, and leaving out merge and compare.
- **The model.** The notes weighed up Hugging Face models against Claude. The agents chose DeepSeek through Hugging Face, which another
  of Joe's apps already used, with a spending limit. Comparing it with Claude is on the to-do list.
- **The backup assistant** that works by simple rules when the agent service is down.
- **Clicks that filter.** Clicking a bar offers "Keep only this" or "Exclude this", and that becomes a step in the history.
- **Examples are copied.** Opening a shared example gives you your own copy, with its history and conversation.
- **The sample data.** Nine datasets, chosen for clear licences: countries, cities, causes of death, jobs and pay, unemployment, books,
  life expectancy, penguins and weather.
- **What a published chart leaves out.** Visitors get a copy of the finished chart. They don't get the history, the chat, or
  columns the chart doesn't use.

## What isn't done

- Password reset emails, and Google and GitHub sign-in. The code is there, but they aren't switched on.
- Treelike's merge and compare.
- Reshaping data, and showing how columns relate to each other. Both were in the notes.
- A security review and proper accessibility testing. This is an early version: please don't upload anything private.
