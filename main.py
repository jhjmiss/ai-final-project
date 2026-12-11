# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import argparse
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            if 설정["이름"] == "가계부":
                원값 = 원값.replace(",", "")
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번의 순회로 계산한다."""
    묶음 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 묶음:
            묶음[분류] = {"합계": 값, "건수": 0, "최댓값": 값}
        else:
            묶음[분류]["합계"] += 값
            if 값 > 묶음[분류]["최댓값"]:
                묶음[분류]["최댓값"] = 값
        묶음[분류]["건수"] += 1
    return 묶음


def 표_찍기(제목, 묶음, 항목, 단위):
    """분류별 집계 표를 기존 서식으로 출력한다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(묶음, key=lambda k: -묶음[k][항목]):
        print("  %-12s %10s %s" % (
            분류, format(묶음[분류][항목], ","), 단위))


def 분석하고_출력하기(남김, 설정, 묶음=None):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    if 묶음 is None:
        묶음 = 묶기(남김)

    표_찍기("분류별 합계", 묶음, "합계", 단위)
    표_찍기("분류별 건수", 묶음, "건수", "건")
    표_찍기("분류별 최댓값", 묶음, "최댓값", 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def csv_내보내기(묶음, 경로="결과.csv"):
    """분류별 합계를 표와 같은 순서로 CSV 파일에 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["분류", "합계"])
        for 분류 in sorted(묶음, key=lambda k: -묶음[k]["합계"]):
            writer.writerow([분류, 묶음[분류]["합계"]])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("이름", nargs="?")
    parser.add_argument("--찾기", metavar="분류")
    parser.add_argument("--내보내기", action="store_true")
    인자 = parser.parse_args()

    if 인자.이름 is None:
        설정 = config.설정()
    elif 인자.이름 in config.DOMAINS:
        설정 = config.DOMAINS[인자.이름]
    else:
        parser.error("지원하지 않는 이름입니다. 허용되는 이름: %s" % (
            " / ".join(config.DOMAINS)))

    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if 인자.찾기 is not None:
        남김 = [행 for 행 in 남김 if 행[1] == 인자.찾기]
        if not 남김:
            print("%s 분류의 기록이 없습니다." % 인자.찾기)

    묶음 = 묶기(남김)
    분석하고_출력하기(남김, 설정, 묶음)
    if 인자.내보내기:
        csv_내보내기(묶음)


if __name__ == "__main__":
    main()
