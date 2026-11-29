import json
from pathlib import Path

from manim import *


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "video_data.json"
if not DATA_PATH.exists():
    raise RuntimeError("Run video_prepare.py before rendering.")
DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))

BACKGROUND = "#10141D"
ACCENT = "#63D6C5"
BLUE = "#78A9FF"
GOLD = "#F2C66D"
MUTED = "#AAB4C3"
WHITE = "#F4F6FA"
RED = "#F08A8A"


def label(content, size=24, color=WHITE, weight=NORMAL):
    return Text(content, font_size=size, color=color, weight=weight, font="DejaVu Sans")


class ReefGuardExplainer(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        self.research_question()
        self.dataset()
        self.temporal_split()
        self.actual_vs_predicted()
        self.model_comparison()
        self.prediction_errors()
        self.temporal_validation()
        self.limitations()

    def research_question(self):
        title = label(
            "Can historical environmental observations\nestimate observed bleaching levels?",
            38,
            WHITE,
            SEMIBOLD,
        ).to_edge(UP, buff=0.75)
        features = [
            "Depth_m", "ClimSST", "Temperature_Mean", "SSTA",
            "SSTA_DHW", "TSA", "TSA_DHW", "Windspeed",
        ]
        grid = VGroup(*[
            label(name, 18, BLUE if i % 2 == 0 else ACCENT)
            for i, name in enumerate(features)
        ]).arrange_in_grid(rows=2, cols=4, buff=(0.55, 0.45)).move_to(UP * 0.45)
        target = label("Percent_Bleached", 30, GOLD, SEMIBOLD).move_to(DOWN * 1.7)
        arrows = VGroup(*[
            Arrow(item.get_bottom(), target.get_top(), buff=0.12, stroke_width=1.5, color=MUTED)
            for item in grid
        ])
        note = label("Historical estimation · not forecasting · no causal claim", 20, MUTED)
        note.next_to(target, DOWN, buff=0.35)
        self.play(FadeIn(title), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(item) for item in grid], lag_ratio=0.08), run_time=1.8)
        self.play(LaggedStart(*[GrowArrow(item) for item in arrows], lag_ratio=0.05), run_time=2.2)
        self.play(FadeIn(target), FadeIn(note), run_time=1.0)
        self.wait(2.2)
        self.play(FadeOut(VGroup(title, grid, arrows, target, note)), run_time=0.8)

    def dataset(self):
        d = DATA["dataset"]
        heading = label("A 2,394-observation historical pilot", 34, WHITE, SEMIBOLD).to_edge(UP, buff=0.45)
        axis = Axes(
            x_range=[0, 100, 20],
            y_range=[0, 600, 100],
            x_length=9.8,
            y_length=4.8,
            axis_config={"color": MUTED, "stroke_width": 1.5},
        ).move_to(DOWN * 0.05)
        x_label = label("Percent_Bleached (%)", 18, MUTED).next_to(axis.x_axis, DOWN, buff=0.18)
        y_label = label("Observations", 18, MUTED).rotate(PI / 2).next_to(axis.y_axis, LEFT, buff=0.18)
        bars = VGroup()
        for bin_info in d["bleaching_histogram"]:
            center = (bin_info["left"] + bin_info["right"]) / 2
            left = axis.c2p(bin_info["left"], 0)
            right = axis.c2p(bin_info["right"], bin_info["count"])
            bar = Rectangle(
                width=max(0.1, axis.c2p(bin_info["right"], 0)[0] - left[0]),
                height=max(0.1, right[1] - axis.c2p(0, 0)[1]),
                fill_color=ACCENT,
                fill_opacity=0.72,
                stroke_width=0,
            )
            bar.move_to(axis.c2p(center, bin_info["count"] / 2))
            bars.add(bar)
        median_x = axis.c2p(d["target_median"], 0)[0]
        median = DashedLine(
            [median_x, axis.c2p(0, 0)[1], 0],
            [median_x, axis.c2p(0, 550)[1], 0],
            color=GOLD,
            stroke_width=2.5,
        )
        median_label = label("median 10.26%", 18, GOLD).next_to(median, UP, buff=0.12)
        q1 = axis.c2p(d["target_q1"], 0)[0]
        q3 = axis.c2p(d["target_q3"], 0)[0]
        iqr_y = axis.c2p(0, 0)[1] - 0.68
        iqr = Line([q1, iqr_y, 0], [q3, iqr_y, 0], color=BLUE, stroke_width=2.5)
        iqr_label = label("IQR 4.3125–20.4%", 16, BLUE).move_to([(q1 + q3) / 2, iqr_y - 0.38, 0])
        stats = label("2005–2016  ·  mean 15.3055%  ·  range 0–100%", 19, MUTED)
        stats.move_to(UP * 2.85)
        self.play(FadeIn(heading), Create(axis), FadeIn(x_label), FadeIn(y_label), run_time=1.2)
        self.play(LaggedStart(*[GrowFromEdge(bar, DOWN) for bar in bars], lag_ratio=0.04), run_time=5.0)
        self.play(Create(median), FadeIn(median_label), run_time=1.0)
        self.play(Create(iqr), FadeIn(iqr_label), run_time=1.2)
        self.play(FadeIn(stats), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(VGroup(heading, axis, x_label, y_label, bars, median, median_label, iqr, iqr_label, stats)), run_time=0.8)

    def temporal_split(self):
        heading = label("The split is chronological", 34, WHITE, SEMIBOLD).to_edge(UP, buff=0.55)
        axis = NumberLine(x_range=[2005, 2016, 1], length=10.2, include_ticks=True, tick_size=0.08, color=MUTED)
        axis.move_to(UP * 0.65)
        train = Rectangle(width=axis.n2p(2015)[0] - axis.n2p(2005)[0] + 0.25, height=0.75,
                          fill_color=BLUE, fill_opacity=0.18, stroke_color=BLUE)
        train.move_to(axis.n2p(2010) + DOWN * 0.78)
        test = Rectangle(width=axis.n2p(2016)[0] - axis.n2p(2015)[0] + 0.28, height=0.75,
                         fill_color=GOLD, fill_opacity=0.22, stroke_color=GOLD)
        test.move_to(axis.n2p(2016) + DOWN * 0.78)
        train_label = label("Training  2,201", 20, BLUE, SEMIBOLD).move_to(train.get_center())
        train_years = label("2005–2015", 17, BLUE).move_to(train.get_bottom() + DOWN * 0.48)
        test_label = label("Test  193", 20, GOLD, SEMIBOLD).move_to(test.get_center())
        test_years = label("2016", 17, GOLD).move_to(test.get_bottom() + DOWN * 0.48)
        formula = label("X  (8 predictors)  →  model  →  Percent_Bleached", 24, WHITE)
        formula.move_to(DOWN * 2.35)
        year_labels = VGroup(*[
            label(str(year), 12, MUTED).move_to(axis.n2p(year) + DOWN * 0.28)
            for year in range(2005, 2017)
        ])
        self.play(FadeIn(heading), Create(axis), FadeIn(year_labels), run_time=1.5)
        self.play(GrowFromEdge(train, LEFT), FadeIn(train_label), FadeIn(train_years), run_time=2.0)
        self.play(GrowFromEdge(test, RIGHT), FadeIn(test_label), FadeIn(test_years), run_time=1.8)
        self.play(FadeIn(formula), run_time=1.2)
        self.wait(2.0)
        self.play(FadeOut(VGroup(heading, axis, year_labels, train, test, train_label, train_years, test_label, test_years, formula)), run_time=0.8)

    def actual_vs_predicted(self):
        heading = label("Actual versus predicted  ·  2016 test set", 32, WHITE, SEMIBOLD).to_edge(UP, buff=0.42)
        actual = DATA["predictions"]["actual"]
        names = ["Median Baseline", "Linear Regression", "Random Forest v1"]
        colors = [GOLD, BLUE, ACCENT]
        panels = VGroup()
        axes = []
        all_points = []
        deviations = []
        for index, (name, color) in enumerate(zip(names, colors)):
            ax = Axes(
                x_range=[0, 80, 20],
                y_range=[0, 80, 20],
                x_length=3.25,
                y_length=3.25,
                axis_config={"color": MUTED, "stroke_width": 1.2},
            ).move_to([-(4.05) + index * 4.05, -0.35, 0])
            axes.append(ax)
            title = label(name, 18, color).next_to(ax, UP, buff=0.18)
            diagonal = Line(ax.c2p(0, 0), ax.c2p(80, 80), color=WHITE, stroke_width=1.2)
            panels.add(ax, title, diagonal)
            points = VGroup(*[
                Dot(ax.c2p(a, p), radius=0.035, color=color, fill_opacity=0.65)
                for a, p in zip(actual, DATA["predictions"]["series"][name])
            ])
            all_points.append(points)
            point_index = max(range(len(actual)), key=lambda i: actual[i]) if name == "Median Baseline" else (
                106 if name == "Linear Regression" else 141
            )
            point_index = min(point_index, len(actual) - 1)
            a = actual[point_index]
            p = DATA["predictions"]["series"][name][point_index]
            deviations.append(Line(ax.c2p(a, a), ax.c2p(a, p), color=RED, stroke_width=2.2))
        xlabels = VGroup(*[
            label("Actual (%)", 14, MUTED).next_to(ax, DOWN, buff=0.24)
            for ax in axes
        ])
        ylabel = label("Predicted (%)", 16, MUTED).rotate(PI / 2).move_to(LEFT * 5.95 + DOWN * 0.35)
        caption = label("Vertical distance = prediction error  ·  diagonal = perfect agreement", 18, MUTED)
        caption.to_edge(DOWN, buff=0.18)
        self.play(FadeIn(heading), run_time=0.8)
        self.play(Create(panels), run_time=2.5)
        for points in all_points:
            self.play(LaggedStart(*[GrowFromCenter(dot) for dot in points], lag_ratio=0.002), run_time=3.2)
        for deviation in deviations:
            self.play(Create(deviation), run_time=0.8)
        self.play(FadeIn(xlabels), FadeIn(ylabel), FadeIn(caption), run_time=1.0)
        self.wait(1.8)
        self.play(FadeOut(VGroup(heading, panels, xlabels, ylabel, caption, *deviations, *all_points)), run_time=1.2)

    def model_comparison(self):
        heading = label("2016 test-set MAE", 34, WHITE, SEMIBOLD).to_edge(UP, buff=0.65)
        values = [
            ("Median baseline", DATA["comparison"]["Median Baseline"], GOLD),
            ("Linear Regression", DATA["comparison"]["Linear Regression"], BLUE),
            ("Random Forest v1", DATA["comparison"]["Random Forest v1"], ACCENT),
        ]
        axis = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 12, 2],
            x_length=9.2,
            y_length=4.5,
            axis_config={"color": MUTED, "stroke_width": 1.5},
        ).move_to(DOWN * 0.25)
        bars = VGroup()
        labels = VGroup()
        for index, (name, mae, color) in enumerate(values):
            x = index + 0.5
            bar = Rectangle(
                width=0.9,
                height=axis.c2p(0, mae)[1] - axis.c2p(0, 0)[1],
                fill_color=color,
                fill_opacity=0.88,
                stroke_width=0,
            )
            bar.move_to([axis.c2p(x, mae / 2)[0], axis.c2p(x, mae / 2)[1], 0])
            bars.add(bar)
            labels.add(
                label(name, 17, WHITE).move_to([axis.c2p(x, 0)[0], axis.c2p(0, -0.7)[1], 0]),
                label(f"{mae:.4f}", 19, color).move_to([axis.c2p(x, mae)[0], axis.c2p(0, mae)[1] + 0.25, 0]),
            )
        unit = label("Mean absolute error · percentage points", 18, MUTED).next_to(axis.y_axis, UP, buff=0.18).shift(RIGHT * 1.2)
        winner = label("Median baseline: lowest MAE", 23, GOLD, SEMIBOLD).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(heading), Create(axis), FadeIn(unit), run_time=1.0)
        for bar, name_label, value_label in zip(bars, labels[::2], labels[1::2]):
            self.play(GrowFromEdge(bar, DOWN), FadeIn(name_label), FadeIn(value_label), run_time=1.8)
        self.play(FadeIn(winner), run_time=1.0)
        self.wait(1.2)
        self.play(FadeOut(VGroup(heading, axis, bars, labels, unit, winner)), run_time=0.8)

    def prediction_errors(self):
        heading = label("Prediction error analysis", 34, WHITE, SEMIBOLD).to_edge(UP, buff=0.55)
        residual_values = [
            value
            for residuals in DATA["residuals"].values()
            for value in residuals
        ]
        minimum = min(residual_values)
        maximum = max(residual_values)
        axis = Axes(
            x_range=[int(minimum) - 5, int(maximum) + 5, 20],
            y_range=[0, 40, 10],
            x_length=9.5,
            y_length=4.5,
            axis_config={"color": MUTED, "stroke_width": 1.5},
        ).move_to(DOWN * 0.15)
        zero_x = axis.c2p(0, 0)[0]
        zero = DashedLine(
            [zero_x, axis.c2p(0, 0)[1], 0],
            [zero_x, axis.c2p(0, 40)[1], 0],
            color=WHITE,
        )
        histograms = VGroup()
        colors = [GOLD, BLUE, ACCENT]
        for model_name, color in zip(["Median Baseline", "Linear Regression", "Random Forest v1"], colors):
            residuals = DATA["residuals"][model_name]
            bin_count = 18
            width = (maximum - minimum) / bin_count
            counts = [0] * bin_count
            for residual in residuals:
                index = int((residual - minimum) / width)
                index = min(max(index, 0), bin_count - 1)
                counts[index] += 1
            for index, count in enumerate(counts):
                if count:
                    left = minimum + index * width
                    rect = Rectangle(
                        width=axis.c2p(left + width, 0)[0] - axis.c2p(left, 0)[0],
                        height=axis.c2p(0, count)[1] - axis.c2p(0, 0)[1],
                        fill_color=color,
                        fill_opacity=0.28,
                        stroke_color=color,
                        stroke_width=0.5,
                    )
                    rect.move_to(axis.c2p(left + width / 2, count / 2))
                    histograms.add(rect)
        equation = label("Residual = Actual − Predicted", 23, WHITE).move_to(UP * 2.1)
        left_note = label("negative  →  overprediction", 18, BLUE).move_to(LEFT * 3.1 + DOWN * 2.5)
        right_note = label("positive  →  underprediction", 18, GOLD).move_to(RIGHT * 3.1 + DOWN * 2.5)
        x_label = label("Residual · percentage points", 18, MUTED).next_to(axis.x_axis, DOWN, buff=0.3)
        self.play(FadeIn(heading), Create(axis), FadeIn(equation), run_time=1.2)
        self.play(Create(zero), run_time=0.8)
        self.play(LaggedStart(*[GrowFromEdge(rect, DOWN) for rect in histograms], lag_ratio=0.03), run_time=5.0)
        self.play(FadeIn(left_note), FadeIn(right_note), FadeIn(x_label), run_time=1.2)
        self.wait(1.2)
        self.play(FadeOut(VGroup(heading, axis, zero, histograms, equation, left_note, right_note, x_label)), run_time=0.8)

    def temporal_validation(self):
        heading = label("Separate temporal validation  ·  RF-2", 32, WHITE, SEMIBOLD).to_edge(UP, buff=0.55)
        axis = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 30, 5],
            x_length=9.5,
            y_length=4.6,
            axis_config={"color": MUTED, "stroke_width": 1.5},
        ).move_to(DOWN * 0.15)
        folds = ["Fold 1", "Fold 2", "Fold 3"]
        periods = ["2010–2011", "2012–2013", "2014–2015"]
        series = [
            ("Median Baseline", GOLD),
            ("RF-1", MUTED),
            ("RF-2", RED),
            ("RF-3", ACCENT),
            ("RF-4", BLUE),
        ]
        lines = {}
        for name, color in series:
            points = [
                axis.c2p(index, DATA["temporal_validation"]["folds"][fold][name])
                for index, fold in enumerate(folds)
            ]
            curve = VMobject().set_points_smoothly(points).set_stroke(color=color, width=4 if name == "RF-2" else 2)
            dots = VGroup(*[
                Dot(point, radius=0.09 if name == "RF-2" else 0.06, color=color)
                for point in points
            ])
            lines[name] = VGroup(curve, dots)
        labels = VGroup(*[
            label(f"{fold}\n{period}", 15, MUTED).move_to(axis.c2p(index, -3.0))
            for index, (fold, period) in enumerate(zip(folds, periods))
        ])
        legend = VGroup(*[
            label(name, 16, color)
            for name, color in series
        ]).arrange(RIGHT, buff=0.28).next_to(heading, DOWN, buff=0.15)
        result = label(
            "RF-2 mean 12.6002  ·  baseline mean 13.9795  ·  wins 1 of 3 folds",
            18,
            WHITE,
        ).to_edge(DOWN, buff=0.22)
        y_label = label("Validation MAE · percentage points", 17, MUTED)
        y_label.next_to(axis.y_axis, UP, buff=0.15)
        self.play(FadeIn(heading), FadeIn(legend), Create(axis), FadeIn(labels), FadeIn(y_label), run_time=1.5)
        for name, _ in series:
            self.play(Create(lines[name]), run_time=2.0)
        self.play(FadeIn(result), run_time=1.0)
        self.wait(1.2)
        self.play(FadeOut(VGroup(heading, legend, axis, labels, y_label, result, *lines.values())), run_time=0.8)

    def limitations(self):
        heading = label("What remains unresolved", 34, WHITE, SEMIBOLD).to_edge(UP, buff=0.65)
        limitations = [
            ("1", "Training and test periods share 22 Site_ID values."),
            ("2", "ClimSST = 262.15 occurs in 187 observations."),
            ("3", "Some feature units and temporal windows are incompletely documented."),
            ("4", "Only six 2016 test observations exceed 30% bleaching."),
        ]
        conclusion = label(
            "An exploratory historical modelling prototype —\n"
            "a starting point for more rigorous conservation-focused research.",
            24,
            ACCENT,
            SEMIBOLD,
        ).move_to(DOWN * 2.2)
        self.play(FadeIn(heading), run_time=0.7)
        for number, statement in limitations:
            number_label = label(number, 26, GOLD, SEMIBOLD).move_to(LEFT * 5.2 + UP * 1.15)
            body = label(statement, 23, WHITE).move_to(UP * 1.15)
            group = VGroup(number_label, body)
            self.play(FadeIn(group, shift=RIGHT * 0.15), run_time=1.5)
            self.wait(1.2)
            self.play(FadeOut(group), run_time=0.45)
        self.play(FadeIn(conclusion), run_time=1.3)
        self.wait(2.0)
