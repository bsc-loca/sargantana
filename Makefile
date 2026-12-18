# *** CI rules ***
lint:
	bash ./scripts/veri_lint.sh
	exit $?	
strict_lint:
	bash ./scripts/veri_lint_strict.sh
	exit $?	
init:
	git config core.hooksPath .githooks
	exit $?	
questa:
	rm -f /tmp/artifact_questa.log
	bash ./scripts/questa_ci.sh
	exit $?	
