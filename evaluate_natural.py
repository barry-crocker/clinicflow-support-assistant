"""Additional development check. Does not import expected outcomes into runtime."""
import argparse,json
from assistant import Assistant,Session,ROOT,APP_VERSION

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',default='natural-before.json');args=p.parse_args()
 bot=Assistant();rows=[]
 for case in json.loads((ROOT/'evaluation/natural-language.json').read_text()):
  # Matches the fictional signed-in identity provided by the demo UI.
  state=Session(requester='DEMO-EMP-001',site='DEMO-SITE-A');turns=[]
  for question,want in zip(case['turns'],case['expected']):
   r=bot.respond(question,state)
   turns.append(dict(question=question,response=r,expected=want,pass_check=r['action'] in want['actions'] and ('procedure' not in want or r['procedure_key']==want['procedure'])))
  rows.append(dict(id=case['id'],turns=turns,passed=all(x['pass_check'] for x in turns)))
 report=dict(app_version=APP_VERSION,corpus_sha256=bot.kb.sha256,scenario_count=len(rows),passed=sum(x['passed'] for x in rows),grading='Mechanical action and exact procedure match only; developer-authored examples, not independent semantic grading.',cases=rows)
 (ROOT/'results'/args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 print('Passed',report['passed'],'of',len(rows))
 for row in rows:
  if not row['passed']: print(row['id'],[(x['response']['action'],x['response']['procedure_key']) for x in row['turns']])
if __name__=='__main__':main()
