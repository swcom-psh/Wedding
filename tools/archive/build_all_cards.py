"""
=============================================================================
Unified Master Generator for Wedding Paper Cards (105mm x 155mm @ 300 DPI)
=============================================================================
Generates all final print deliverables and preview comparison boards:
1. 단독컷 4종 (야외, 자판기, 이자카야, 스튜디오) - 컬러 & 흑백
2. 2컷 세로형 (들기 + 클로즈업) - 컬러 & 흑백
3. 청첩장 뒷면 (하트 모바일 청첩장 QR + 부모님 + 교통편)
4. 종합 비교 보드 (4종 전체 비교, 2컷 비교)
=============================================================================
"""
import subprocess
import sys
import os

def run_script(script_name, description):
    print(f"\n==========================================")
    print(f"▶ {description} ({script_name})")
    print(f"==========================================")
    res = subprocess.run([sys.executable, os.path.join("tools", script_name)], capture_output=True, text=True, encoding="utf-8")
    print(res.stdout)
    if res.returncode != 0:
        print(f"ERROR running {script_name}:")
        print(res.stderr)
        return False
    return True

def main():
    print("=" * 60)
    print("종이 청첩장 전체 일괄 생성 시작 (300 DPI 인쇄용)")
    print("=" * 60)
    
    # 1. Single photo cards
    if not run_script("build_centered_reference_cards.py", "단독컷 4종 (야외/자판기/이자카야/스튜디오) 생성"):
        return
        
    # 2. 2-cut stacked cards
    if not run_script("build_2cut_card.py", "2컷 세로형 (야외 들기 + 클로즈업) 생성"):
        return
        
    # 3. Back card
    if not run_script("build_new_back_card.py", "청첩장 뒷면 (하트 QR + 부모님 + 안내) 생성"):
        return
        
    print("\n" + "=" * 60)
    print("★ 전체 청첩장 생성 완료!")
    print("저장 폴더: output/paper_cards/")
    print("  - 앞면 단독컷: 야외_컬러.png, 자판기_컬러.png, 이자카야_컬러.png, 스튜디오_컬러.png (각 흑백 포함)")
    print("  - 앞면 2컷형:  2컷_컬러.png, 2컷_흑백.png")
    print("  - 뒷면 안내문: 뒷면.png")
    print("  - 비교 보드:   comparison_4_photos_all.jpg, comparison_2cut.jpg")
    print("=" * 60)

if __name__ == "__main__":
    main()

