# Transfer to a person

**In this prototype the transfer is simulated.** The agent says "Your call is being transferred to a colleague now." and the call then ends. Nobody is dialled, because testing is by web call only.

The hang-up rules are in [../hangup.md](../hangup.md). They go in Bolna under Agent > Hangup using a prompt.

## For a real launch

Add Bolna's built-in Transfer Call tool (Tools tab), and change the prompt so the agent calls it.

**Description (Prompt):** Use this at once when anyone is hurt, when the caller disputes or complains about a claim decision, after two failed verification checks, or when the caller asks for a human. Also use it when the caller accepts your offer to speak to a colleague. An injury needs no verification first.

**Transfer destination:** `<TRANSFER_NUMBER>`, typed only in Bolna

**Pre-tool message:** Please stay on the line. / कृपया लाइन पर बने रहिए।
