# RQ2 small models on Colab: steps

1. Open `nlp_project_rq2_small_models_final.ipynb` in Google Colab (File > Upload notebook).
2. Runtime > Change runtime type > **L4 GPU** (or A100). Do not use a T4: the bf16 Llama row needs bf16 support.
3. Accept the Llama 3.2 licence on Hugging Face, and add your read token as a Colab secret named `HF_TOKEN` (key icon on the left). Turn on notebook access for it.
4. Keep the settings as they are. In particular `RERUN_ORIGINALS = True`, so the original wording of the changed questions is also run as a same-day control.
5. Runtime > Run all. When asked, upload `nlp_project_rq2_inputs_final.zip`.
6. At the end the notebook downloads `nlp_project_rq2_small_models_results.zip`. Send that zip back.

Time: about 10-15 minutes per model for the edited questions (662 calls each), about the same again for the control, plus a few minutes to load each model. If Colab disconnects, run all again; it resumes where it stopped.
