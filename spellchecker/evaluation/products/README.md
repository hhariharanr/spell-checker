# Existing-product comparison (report section 4.4)

Common subset: `sents.tsv` (8 sentences from the Task A and Task B datasets).

```bash
# Hunspell and GNU Aspell (Debian/Ubuntu)
sudo apt-get install hunspell hunspell-en-us aspell aspell-en
cut -f2 sents.tsv | hunspell -d en_US -a
cut -f2 sents.tsv | aspell -a -l en_US

# LanguageTool 6.6 open-source library (needs Java and Maven)
mvn -q -s settings.xml dependency:copy-dependencies -DoutputDirectory=lib
javac -cp "lib/*" Run.java
java -cp "lib/*:." Run sents.tsv
```

Raw outputs of the runs used in the report are in `../results/products_*.txt`.
