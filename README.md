# Hi, I'm Yang / 俞洋

<a href="https://github.com/eyesofish/ads-agent-post-training-lab/blob/main/REPORT.md">
  <picture>
    <source media="(prefers-color-scheme: dark) and (max-width: 540px), (prefers-color-scheme: dark) and (min-width: 768px) and (max-width: 825px)" srcset="assets/steps-narrow-dark.svg">
    <source media="(max-width: 540px), (min-width: 768px) and (max-width: 825px)" srcset="assets/steps-narrow-light.svg">
    <source media="(prefers-color-scheme: dark) and (max-width: 660px), (prefers-color-scheme: dark) and (min-width: 768px) and (max-width: 945px)" srcset="assets/steps-medium-dark.svg">
    <source media="(max-width: 660px), (min-width: 768px) and (max-width: 945px)" srcset="assets/steps-medium-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="assets/steps-wide-dark.svg">
    <img src="assets/steps-wide-light.svg" alt="A step chart headed “Some training runs made things worse. Those results are still in the report.” It shows task success on a frozen 100-scenario benchmark: base model 20%, SFT v2 63%, the first DPO run down to 30%, DPO v2 74% and selected, online RL 73% after 5 updates and down to 67% after 150. With an evidence verifier the system reaches 100%, a deterministic guard rather than raw model accuracy.">
  </picture>
</a>

I'm a CS master's student at UC Davis, graduating in May 2027. I spent summer 2026
as a software engineering intern at Microsoft in Suzhou.

Lately, I've been building AI agents and working on the backend systems around
them. A lot of that work happens around the model: keeping search indexes in sync,
putting limits on tool calls, and recovering from failed steps.

At Microsoft, I worked on long-session recovery in GitHub Copilot CLI. A
conversation could grow too large to send, and the command meant to shorten it
could hit the same limit. I helped fix the recovery path so the existing session
could continue.

## Play something

<p>
  <a href="https://eyesofish.github.io/the-vegetarian/"><img src="assets/four-am.svg" width="47.6%" alt="An animated cover: a woman at an open fridge at 4 a.m., a white dog in a summer yard, a candlelit dinner with a man in a plaid suit, and two eyes held open by metal clamps."></a>
  <a href="https://eyesofish.github.io/every-step-makes-sense/"><img src="assets/every-step-makes-sense.png" width="51%" alt="The cover of Every Step Makes Sense: the title in dark blue over a row of city buildings with lit windows, and small figures standing along a yellow street."></a>
</p>

### 凌晨四点 / 4 A.M.

It's 4 a.m. You're standing barefoot at the fridge. Behind you, your husband asks
what you're doing.

You had a dream, and you don't want to eat meat anymore. That's all. By spring,
the whole family will be at the table, trying to change your mind.

What you say decides which of eight endings you reach. One is warm. One comes with
a dinner invitation you should probably think about. One never ends.

**[Play in the browser →](https://eyesofish.github.io/the-vegetarian/)** About ten
minutes, in Chinese, nothing to install.
[Source](https://github.com/eyesofish/the-vegetarian)

你只是做了一个梦，不想再吃肉了。可是全家人都坐在桌边，等着你张嘴。

<sub>A free, unofficial adaptation of the first part of Han Kang's *The Vegetarian*.
Contains domestic violence, self-harm, and drug dependence, none of it shown
graphically.</sub>

### Every Step Makes Sense / 每一步都合理

Your company just built AGI. You have twelve forms to sign, and not one of them
looks like a bad idea.

There are six endings, each named after a term from AI or programming and then
taken literally.

**[Play in the browser →](https://eyesofish.github.io/every-step-makes-sense/)** In
English or Chinese, and you can switch at any point. Nothing to install.
[Source](https://github.com/eyesofish/every-step-makes-sense)

你的公司刚造出 AGI，有十二份文件等你签字，没有一份看上去像坏主意。

## A few projects

[`software_reco`](https://github.com/eyesofish/software_reco) is a software
recommendation app that works with text and images, with a React chat UI backed by
Spring Boot and FastAPI. Recent work includes moving keyword search to
Elasticsearch and keeping it in sync with the vector index. A slow search source
can time out while the other results still make it into the answer. The agent has
tool-call limits and can pause for human confirmation.

[`ads-agent-post-training-lab`](https://github.com/eyesofish/ads-agent-post-training-lab)
is a small lab for training and testing an agent in a synthetic advertising
environment. It brings together tool execution, recovery, and experiments with
LoRA and DPO. Some training runs made things worse; those results are still in
[the report](https://github.com/eyesofish/ads-agent-post-training-lab/blob/main/REPORT.md)
alongside the improvements.

My [`ResilientDB work`](https://github.com/eyesofish/incubator-resilientdb) adds a
Raft implementation alongside the existing PBFT path. My work covers leader election,
log replication, persistence, and snapshots. It's a C++ project in my own
repository, separate from the upstream Apache project.

[`NewsIntentRec`](https://github.com/eyesofish/news-intent-rec) is a news
recommendation and search app built on the public MIND dataset. In the offline
ranking experiments, LightGBM beat the popularity baseline, while adding ALS
didn't improve Recall@10. The repo includes both results and the evaluation setup.

## Small tools and open source

I also built
[`terminal-image-paste`](https://github.com/eyesofish/terminal-image-paste), a VS Code
extension for pasting clipboard images into terminal coding tools. It saves the
image and inserts its file path. There's an installable VSIX in the releases.

My upstream contributions include a
[merged fix to a FlashQLA example](https://github.com/QwenLM/FlashQLA/pull/37)
and a
[merged backtest fix in financial-transformer](https://github.com/Daniel-PoChien/financial-transformer/pull/1),
plus merged documentation fixes in MNN, Amazon Braket, Netflix Atlas, Netflix DGS,
and Sentry docs.
[Other pull requests are here.](https://github.com/search?q=author%3Aeyesofish+is%3Apr&type=pullrequests)

## What's next

A bit of news from this recruiting season: I've received a letter of intent from
Meituan for a 2027 graduate role.

I'm open to 2027 new-grad opportunities in AI applications and backend engineering,
in the US or China.

也欢迎用中文交流。我在 UC Davis 读 CS 硕士，最近主要做 AI Agent 和后端。
这里有项目代码，也有一些没跑赢 baseline 的实验。
2026 年做成的、没做成的、还悬着的，都记在[这一页年报](https://eyesofish.github.io/2026/)里。

You can reach me by
[email](mailto:devilsrocbuddhasgildedimage@gmail.com) or on
[LinkedIn](https://linkedin.com/in/yy030305).
