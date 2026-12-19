    // Offline questions are grounded in this build's scenes. A clue never
    // completes a task, grants an object or exposes the scored answer index.
    TArray<PodLine> OpenGuide;
    FString PodSession;
    FString PodName() const
    {
        if(Test.Active())return Id(Test.Active())+TEXT("   ")+Card(Case());
        return Test.Pending()?Header:(Area.Yard?TEXT("해진조선"):TEXT("세이프팩토리 본단지"))+FString(TEXT("   ·   자유 탐방"));
    }
    FString PodPrompt(int which) const
    {
        if(!Test.Active()){
            if(which==0)return TEXT("어디로 가야 해?");
            if(which==1)return TEXT("작업은 어떻게 봐?");
            return Area.Yard?TEXT("본단지로 가려면?"):TEXT("조선소로 가려면?");
        }
        if(which==0)return Test.Done()?TEXT("누구에게 인계해?"):Stopped()?TEXT("다음에 뭘 할까?"):TEXT("어디를 먼저 확인할까?");
        if(which==1)return Stopped()?TEXT("조치 순서가 정해져 있어?"):TEXT("작업자에게 뭘 물어볼까?");
        return TEXT("어떤 점이 위험해?");
    }
    FString PodRoute() const
    {
        if(Test.Phase==Stage::Phone)return Test.OutsideFifth?
            TEXT("해진조선에서 걸려 온 전화를 받으세요. 화면의 통화 안내를 따라가면 됩니다."):
            TEXT("다섯 번째 공장 출구로 나가세요. 공장 밖에서 해진조선의 전화를 받게 됩니다.");
        if(Test.Phase==Stage::Transfer)return TEXT("바닥의 노란 화살표를 따라 G1 승차장으로 가서 E로 타세요. 주차장에서 오른쪽으로 크게 돌아 G1을 나가세요. 교차로에서 우회전한 뒤 왼쪽 해진조선 정문으로 들어가요. 주차되면 E로 내리세요.");
        if(Test.Phase==Stage::Entrance)return Header+TEXT(" 쪽으로 바닥의 노란 화살표를 따라가세요. M으로 전체 지도를 확인할 수 있어요. ")+Task;
        if(Test.Phase==Stage::Results)return TEXT("Esc 메뉴의 현장 수첩을 연 다음 5번에서 조치한 내용과 점수를 다시 확인할 수 있어요.");
        return TEXT("M으로 지도를 보세요. 개별 사고 연습은 Esc 메뉴의 현장 수첩에서 3번을 누르면 시작해요.");
    }
    FString PodWhere(const JO& x) const
    {
        if(!x)return FString();
        const double dist=V::Dist2D(Here,Pos(x,TEXT("stand")));
        if(dist<105.)return TEXT("바로 앞");
        const double diff=FMath::UnwindDegrees((Pos(x,TEXT("stand"))-Here).Rotation().Yaw-Compass);
        const TCHAR* dir=FMath::Abs(diff)>141.?TEXT("뒤쪽"):FMath::Abs(diff)<27.?TEXT("앞쪽"):diff>0.?TEXT("오른쪽"):TEXT("왼쪽");
        return FString(dir)+TEXT(" 약 ")+Distance(dist);
    }
    FString PodItem(const JO& x) const
    {
        if(!x)return Task;
        const int token=IndexOf(x);
        if(DoneAt(token))return Str(x,TEXT("verb"))+TEXT(" 절차는 마쳤어요. ")+Task;
        if(Pick(x)&&Held(token)){
            for(const auto& entry:Parts()){
                auto use=entry->AsObject();
                if(!Pick(use)&&Source(use)==token&&VisibleObject(use))return PodItem(use);
            }
        }
        FString answer;
        if(Pick(x)){
            if(!VisibleObject(x))return Str(x,TEXT("name"))+TEXT(" 관련 작업은 이미 처리했어요. ")+Task;
            return Str(x,TEXT("name"))+TEXT(" 위치는 ‘")+Str(x,TEXT("where"))+TEXT("’예요. ")+
                PodWhere(x)+TEXT("에서 물건을 찾아 가까이 다가간 뒤 더블클릭하세요.");
        }
        const int bit=Num(x,TEXT("bit"));
        if(const int missing=Test.Missing(bit))return TEXT("이 작업에는 먼저 확인할 항목이 있어요. ")+Missing(missing);
        const int prev=Num(x,TEXT("depend"))&~Test.Current.Placed;
        if(prev)for(const auto& entry:Parts()){
            const JO earlier=entry->AsObject();
            if(Tile(IndexOf(earlier))&prev)return TEXT("먼저 ‘")+Str(earlier,TEXT("verb"))+TEXT("’ 단계를 확인하세요.");
        }
        if(Source(x)>=0&&!Held(Source(x))){
            const JO source=Object(Source(x));
            if(source&&VisibleObject(source))return PodItem(source);
        }
        answer=PodWhere(x)+TEXT("에 있는 ‘")+Caption(x)+TEXT("’ 표시를 찾으세요. ");
        if(Source(x)>=0)answer+=TEXT("소지품에서 ‘")+Str(Object(Source(x)),TEXT("name"))+TEXT("’ 선택 후 ");
        return answer+TEXT("대상에 다가가 더블클릭하세요. 이번 동작은 ‘")+Str(x,TEXT("verb"))+TEXT("’예요.");
    }
    PodLine ComposePod(const FString& text)const
    {
        PodLine out;
        out.Question=text;
        const int id=Test.Active();
        FString q=text.ToLower().Replace(TEXT(" "),TEXT(""));
        auto mentions=[&](std::initializer_list<const TCHAR*> words){
            for(const TCHAR* s:words)if(q.Contains(s))return true;
            return false;
        };
        out.Source=TEXT("현장 안내   ·   감점 없음");
        if(mentions({TEXT("키보드"),TEXT("조작법"),TEXT("달리기"),TEXT("달려"),TEXT("시점"),TEXT("단축키")})){
            out.Reply=TEXT("W 또는 위 방향키를 연속으로 두 번 누르고 유지하면 달립니다. V는 시점 전환, E는 대화와 출입, M은 지도예요.");
            return out;
        }
        if(mentions({TEXT("채점"),TEXT("감점"),TEXT("점수"),TEXT("몇점")})){
            out.Reply=TEXT("5건 모두 10점 만점에 각각 6점 이상이어야 해요. 새 사고 힌트를 받으면 1점이 줄어요. 창을 열거나 같은 답변을 다시 읽을 때는 점수가 그대로예요.");
            return out;
        }
        if(!id){
            if(mentions({TEXT("관찰"),TEXT("어떻게봐"),TEXT("공정"),TEXT("작업자")})){
                out.Reply=TEXT("작업대에 가까이 가서 흰색 E가 보일 때 E를 누르면 담당 작업을 확인할 수 있어요.");
            }else if(mentions({TEXT("조선소"),TEXT("해진"),TEXT("본단지"),TEXT("조선으로")})){
                out.Reply=Test.Pending()?TEXT("평가에서는 본단지 다섯 건을 마치고 마지막 공장 밖에서 지원 전화를 받아요. ")+PodRoute():
                    TEXT("자유 탐방에서 Esc 메뉴의 현장 수첩을 열고 2, 1, 9를 누르면 차량 옆에서 시작해요. E로 타고 W로 가속해요. G1 밖 교차로에서 우회전하고 왼쪽 해진조선 정문으로 진입하세요. W와 G를 함께 누르면 조향을 도와드려요.");
            }else out.Reply=PodRoute();
            return out;
        }
        struct Clue{const TCHAR* Risk;const TCHAR* Ask;};
        static constexpr Clue scenes[]={
            {TEXT("멈춘 프레스에서도 전원 표시는 어떻게 보이는지 살펴보세요. 금형 사이에 남은 조각을 꺼낼 때 슬라이드가 움직이는 장면을 떠올려 보세요."),TEXT("정지 버튼을 누른 뒤 어떤 표시가 남았는지, 누가 다시 가동할 수 있는지 물어보세요.")}, // S01
            {TEXT("벨트 이음선과 뒤쪽 풀리의 표시를 지켜보세요. 이물질이 끼어 있는 위치를 지나 계속 움직이고 있나요?"),TEXT("컨베이어를 멈췄는지, 속도만 줄인 상태인지 물어보세요.")}, // S02
            {TEXT("상자를 든 보행자가 지게차를 처음 볼 수 있는 지점과 보행선이 끊긴 지점을 비교해 보세요."),TEXT("운전원과 보행자에게 각각 상대가 언제부터 보이는지 물어보세요.")}, // S03
            {TEXT("작업자가 다음 발을 디딜 자리를 따라가 보세요. 걷던 발판이 끝나면 발밑에 무엇이 남아 있나요?"),TEXT("어디까지 걸어가서 점검하는지, 발판 끝에서 이상을 느낀 적이 있는지 물어보세요.")}, // S04
            {TEXT("배관이 교차하는 곳 아래로 빈 공간이 보입니다. 발을 디딜 통로가 어디에서 끊기는지 살펴보세요."),TEXT("어디로 건너갈 생각이었는지, 발을 놓을 곳과 손잡이가 있는지 물어보세요.")}, // S05
            {TEXT("천장 고정부와 사다리 중심을 비교해 보세요. 작업자의 두 손이 조명에 가면 몸이 어느 쪽으로 쏠리나요?"),TEXT("조명을 양손으로 들고도 설치 지점에 닿는지 물어보세요.")}, // S06
            {TEXT("세척대 옆 용접 불티가 어디까지 날아가는지 살펴보세요. 희석제와 사용한 천의 위치도 같이 보세요."),TEXT("세척 담당자에게 사용한 천을 어디에 두는지, 옆 칸에는 지금 어떤 작업을 하는지 물어보세요.")}, // S07
            {TEXT("용기 안과 호스 연결부 바깥을 구분해 보세요. 방울이 처음 맺히는 지점과 작업자의 손이 있는 위치가 중요해요."),TEXT("언제부터 어느 연결부에 방울이 맺혔는지, 충전 상태는 어땠는지 물어보세요.")}, // S08
            {TEXT("열린 수전반과 젖은 바닥을 동시에 보세요. 정전 여부와 점검 기록은 서로 일치하나요?"),TEXT("바닥의 액체를 처음 본 시점과 전원 상태를 확인한 사람이 있는지 물어보세요.")}, // S09
            {TEXT("적재 맨 아래 받침의 끝에서 수직선을 그어 보세요. 그 선을 넘어 통로 쪽으로 나온 포대가 보이나요?"),TEXT("처음 적재했을 때와 비교해 어느 단이 통로 쪽으로 더 튀어나왔는지 물어보세요.")}, // S10
            {TEXT("드럼통의 겉모습과 이전 내용물 기록을 구분해 보세요. 불꽃이 닿는 위치가 어디인지도 단서예요."),TEXT("이전에 무엇을 담았는지, 세척과 잔류물 확인 기록을 봤는지 물어보세요.")}, // S11
            {TEXT("받침대 옆 물기와 피복이 벗겨진 전원선을 살펴보세요. 사고 영상에서 작업자가 손을 짚은 부분은 금속 외함이에요."),TEXT("어디에 손이 닿았을 때 이상했는지, 분쇄기가 그때도 돌아갔는지 물어보세요.")}, // S12
            {TEXT("검사하려는 배관 밖에서부터 아르곤 호스가 이어지는 경로를 눈으로 따라가 보세요."),TEXT("검사 구간에 연결된 가스 호스가 남았는지, 내부 상태는 어떻게 확인했는지 물어보세요.")}, // S13
            {TEXT("회전하는 척과 손에 든 긴 사포의 끝을 같이 보세요. 사포 끝이 어느 방향으로 끌려가나요?"),TEXT("사포를 어떻게 잡고 연마할 계획이었는지, 선반이 움직이는지 물어보세요.")}, // S14
            {TEXT("반죽 찌꺼기가 묻은 두 롤러의 회전 방향을 보세요. 천이 표면을 따라가면 두 롤러 사이로 들어갈까요?"),TEXT("천으로 어느 부분을 닦으려는지, 청소 중에도 롤러를 돌릴 생각인지 물어보세요.")}, // S15
            {TEXT("들고 있는 자재가 발밑을 가립니다. 금속 지붕과 반투명 채광창의 경계를 찾아보세요."),TEXT("자재를 들고 이동할 때 채광창의 경계가 보이는지 물어보세요.")}, // S16
            {TEXT("매달린 작업대 아래의 사람과 흔들리는 줄을 함께 보세요. 줄걸이에 보풀이나 눌린 자국이 있나요?"),TEXT("줄걸이 마모를 언제 확인했는지, 인양 경로 아래 누가 있는지 물어보세요.")}, // S17
            {TEXT("코일카 받침과 코일의 중심이 서로 맞는지 보세요. 기울어질 때 사람이 있는 쪽까지 따라가 보세요."),TEXT("받침이 언제부터 기울었는지, 코일이 움직인 방향이 어디였는지 물어보세요.")}, // S18
            {TEXT("사일로 입구와 바닥에 쌓인 미세한 가루를 찾으세요. 청소를 시작한 뒤 가루가 공기 중으로 퍼지는 장면이 단서예요."),TEXT("무슨 도구로 남은 분말을 치우려 했는지, 어디에 분진이 쌓였는지 물어보세요.")}, // S19
            {TEXT("불씨가 남은 난로와 받침판의 통을 같이 보세요. 통에 적힌 용도와 작업자가 하려는 일이 일치하나요?"),TEXT("난로에 불씨가 남았는지, 가져온 통을 원래 어디에 쓰는지 물어보세요.")}, // S20
            {TEXT("용접기 스위치와 입력 케이블이 연결된 상위 전원은 위치가 달라요. 케이블이 어디에서 오는지 눈으로 확인해 보세요."),TEXT("어느 스위치를 껐는지, 입력 쪽 상태를 누가 확인했는지 물어보세요.")}, // S21
            {TEXT("작업자가 잡은 세척건에서 물 호스를 따라가 보세요. 전원이 연결된 세척기 본체와 젖은 작업 위치가 어떻게 이어지나요?"),TEXT("세척 중 어디를 잡았을 때 이상을 느꼈는지, 어떤 장비에 연결돼 있었는지 물어보세요.")}, // S22
            {TEXT("활성탄탑 하부 연결부와 바로 옆 온도계·압력계를 보세요. 배출 기록에 확인되지 않은 항목이 있나요?"),TEXT("연결부를 풀기 전 내부 응축수와 압력 상태를 누가 확인했는지 물어보세요.")}, // S23
            {TEXT("교체할 호스와 바로 옆 용기 작동부가 얼마나 가까운지 살펴보세요. 용기실 출입 기록도 단서예요."),TEXT("호스 교체 작업자 외에 누가 용기실에 있는지, 사전 점검 기록이 있는지 물어보세요.")}, // S24
        };
        if(id<1||id>int(UE_ARRAY_COUNT(scenes))||!Job()){out.Reply=TEXT("현장 기록을 불러오고 있어요. 잠시 뒤 다시 열어 주세요.");return out;}
        const Clue& clue=scenes[id-1];
        int bit=NeedTalk()?STOP:Test.Done()?512:Num(Object(Aim),TEXT("bit"));
        int match=-1,score=1;
        for(const auto& e:Parts()){
            const JO x=e->AsObject();
            for(const TCHAR* key:{TEXT("label"),TEXT("name"),TEXT("where")}){
                const FString word=Str(x,key).Replace(TEXT(" "),TEXT(""));
                if(word.Len()<2||!q.Contains(word))continue;
                int weight=word.Len()*2+(Pick(x)?1:0);
                if(weight>score){score=weight;match=IndexOf(x);}
            }
        }
        if(match>=0&&InField())bit=Num(Object(match),TEXT("bit"));
        const JO basis=Test.Goal(id,bit);
        out.Source=Id(id)+TEXT("   ·   현장 관찰");
        if(mentions({TEXT("질문"),TEXT("물어"),TEXT("묻"),TEXT("진술"),TEXT("말했"),TEXT("증언")})){
            out.Reply=Stopped()?TEXT("작업자가 처음에 이렇게 이야기했어요. “")+Str(Case(),TEXT("speech"))+TEXT("”"):FString(clue.Ask);
            out.Source=Id(id)+TEXT("   ·   작업자 대화");
        }else if(mentions({TEXT("원인"),TEXT("위험"),TEXT("사고"),TEXT("단서"),TEXT("관찰"),TEXT("문제"),TEXT("주의")})){
            out.Reply=FString(clue.Risk);
            if(Stopped())out.Reply=TEXT("사고 당시를 떠올려 보세요. ")+out.Reply;
        }else if(mentions({TEXT("이유"),TEXT("법규"),TEXT("법령"),TEXT("조항"),TEXT("규정"),TEXT("근거"),TEXT("왜"),TEXT("필요해")})&&basis){
            out.Reply=Str(basis,TEXT("why"),clue.Risk);
            out.Source=Id(id)+TEXT("   ·   ")+Str(basis,TEXT("cite"),TEXT("조치 근거"));
        }else if(mentions({TEXT("순서"),TEXT("선행"),TEXT("조건"),TEXT("다음단계")})&&InField()){
            TArray<FString> ready;
            for(int k:{1,2,4,8,HELPER})if((Test.All(id)&k)&&!(Test.Current.Mask&k)&&!Test.Missing(k))ready.Add(Label(id,k));
            out.Reply=ready.Num()>1?TEXT("지금은 아래 조치 중 어느 것부터 진행해도 돼요. "):TEXT("지금 진행할 수 있는 조치는 한 가지예요. ");
            out.Reply+=FString::Join(ready,TEXT(" / "));
            out.Source=Id(id)+TEXT("   ·   조치 선행조건");
        }else if(match>=0||mentions({TEXT("어디"),TEXT("어떻게"),TEXT("먼저"),TEXT("방법"),TEXT("뭐"),TEXT("뭘"),TEXT("다음"),TEXT("처음"),TEXT("시작"),TEXT("할까"),
                TEXT("위치"),TEXT("찾"),TEXT("조치"),TEXT("대피"),TEXT("작업자"),TEXT("대화"),TEXT("반장"),TEXT("인계"),TEXT("누구"),TEXT("실행"),TEXT("도와"),TEXT("힌트"),TEXT("설치"),
                TEXT("챙"),TEXT("가방"),TEXT("도구"),TEXT("아이템"),TEXT("도움"),TEXT("막혔"),TEXT("진행"),TEXT("확인"),TEXT("순서")})){
            out.Source=Id(id)+TEXT("   ·   ")+Str(Job(),TEXT("zone"));
            if(NeedTalk()){
                const FString who=Str(Interview(NearestWorker),TEXT("speaker"));
                out.Reply=AwaitPartner()?TEXT("한 사람과 이야기를 마쳤어요. 다른 작업자도 직접 만나야 해요. "):TEXT("이 장면에서는 먼저 작업을 멈추고 대피를 요청해요. ");
                if(Here.Z<195.&&(id==4||id==19))out.Reply+=TEXT("점검 계단으로 올라가세요. ");
                if(id==24&&Here.Z<644.)out.Reply+=TEXT("의장 안벽 승선 통로를 이용하세요. ");
                out.Reply+=TEXT("주황 화살표 아래 ‘")+who+TEXT("’ 작업자 근처에서 E를 누르세요.");
            }else if(Test.Done()){
                out.Reply=TEXT("노란 안전모를 쓴 ‘")+Str(Job(),TEXT("chief"))+TEXT("’에게 다가가 E로 대화하세요. 마지막 확인 항목은 ‘")+Str(Case(),TEXT("verify"))+TEXT("’예요.");
            }else {
                const int target=match>=0?match:Aim;
                out.Reply=PodItem(Object(target));
                // Walking to the very same item changes its compass bearing
                // and range. It must not turn that hint into a paid one again.
                out.Key=FString::Printf(TEXT("object/%d/%d/%d/%d"),target,Test.Current.Mask,
                                        Test.Current.Taken,Test.Current.Placed);
            }
        }else{
            out.Reply=TEXT("이 현장의 작업자, 위험한 지점, 필요한 물건이나 조치 순서를 물어보세요. 아래 질문을 선택한 뒤 내용을 바꿔도 좋아요.");
            return out;
        }
        out.Charged=!out.Reply.IsEmpty();
        return out;
    }
