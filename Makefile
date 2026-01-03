.PHONY: install backend frontend test inference clean

install:
	pip install -r requirements.txt
	python -m spacy download en_core_web_sm
	cd nlpwebsite/frontend && npm.cmd install

backend:
	cd nlpwebsite/backend && python app.py

frontend:
	cd nlpwebsite/frontend && npm.cmd run dev

test:
	python -m tests.test_demo

inference:
	@if [ -z "$(FILE)" ]; then \
		echo "Usage: make inference FILE=<pdf_path>"; \
	else \
		python -m core.inference "$(FILE)"; \
	fi

clean:
	python -c "import os, shutil, glob; [os.remove(f) for f in glob.glob('*.pyc') + glob.glob('**/*.pyc', recursive=True)]; [shutil.rmtree(d) for d in glob.glob('**/__pycache__', recursive=True)]"
