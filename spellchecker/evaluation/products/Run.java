import java.nio.file.*; import java.util.*;
import org.languagetool.*; import org.languagetool.language.AmericanEnglish; import org.languagetool.rules.RuleMatch;
public class Run { public static void main(String[] a) throws Exception {
  JLanguageTool lt = new JLanguageTool(Languages.getLanguageForShortCode("en-US"));
  System.out.println("LanguageTool " + JLanguageTool.VERSION);
  for (String line : Files.readAllLines(Paths.get(a[0]))) { String[] p = line.split("\t", 2);
    List<RuleMatch> ms = lt.check(p[1]);
    System.out.println(p[0] + " | " + p[1] + " | matches: " + ms.size());
    for (RuleMatch m : ms) { List<String> s = m.getSuggestedReplacements();
      System.out.println("    word='" + p[1].substring(m.getFromPos(), m.getToPos()) + "' rule=" + m.getRule().getId() + " category=" + m.getRule().getCategory().getName() + " type=" + m.getRule().getLocQualityIssueType() + "\n      message: " + m.getMessage().replaceAll("<[^>]+>", "'") + "\n      suggestions(" + s.size() + "): " + s.subList(0, Math.min(6, s.size()))); } } } }
