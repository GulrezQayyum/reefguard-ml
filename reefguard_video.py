from manim import *


# Render a preview with: manim -pql reefguard_video.py ReefGuardExplainer
# Feature-vector and pipeline visuals are schematic, not raw observations.
class ReefGuardExplainer(Scene):
    def construct(self):
        self.camera.background_color = "#10141D"

        accent = "#63D6C5"
        blue = "#78A9FF"
        gold = "#F2C66D"
        muted = "#AAB4C3"
        white = "#F4F6FA"
        red = "#F08A8A"

        def label(text, size=22, color=muted):
            return Text(text, font_size=size, color=color, font="DejaVu Sans")

        def heading(text, size=34):
            return Text(text, font_size=size, color=white, weight=SEMIBOLD, font="DejaVu Sans")

        # 1. The question
        title = Text(
            "Can historical observations\nhelp explain coral bleaching?",
            font_size=40,
            line_spacing=0.9,
            color=white,
            weight=SEMIBOLD,
            font="DejaVu Sans",
        )
        subtitle = label("A ReefGuard-ML historical-data experiment", 23, accent)
        subtitle.next_to(title, DOWN, buff=0.4)
        self.play(Write(title), run_time=2.2)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.8)
        self.wait(4)
        self.play(FadeOut(VGroup(title, subtitle)), run_time=0.7)

        question = heading("Bleaching is observed alongside changing conditions.", 30)
        question.to_edge(UP, buff=0.6)
        conditions = VGroup(
            label("Temperature", 25, gold),
            label("Heat stress", 25, red),
            label("Depth", 25, blue),
            label("Wind speed", 25, accent),
        ).arrange(RIGHT, buff=0.55)
        conditions.move_to(UP * 0.35)
        prompt = Text(
            "Can environmental predictors estimate measured bleaching?",
            font_size=26,
            color=white,
            font="DejaVu Sans",
        ).move_to(DOWN * 1.15)
        self.play(FadeIn(question, shift=DOWN * 0.15))
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.15) for item in conditions], lag_ratio=0.15))
        self.play(FadeIn(prompt), run_time=0.8)
        self.wait(4.5)
        self.play(FadeOut(VGroup(question, conditions, prompt)), run_time=0.7)

        # 2. Dataset and schematic feature vector
        title = heading("A small historical dataset", 34).to_edge(UP, buff=0.45)
        count = Text("2,394", font_size=56, color=accent, weight=SEMIBOLD, font="DejaVu Sans")
        count_label = label("observations · 2005–2016", 21, white)
        count_group = VGroup(count, count_label).arrange(DOWN, buff=0.12)
        count_group.move_to(LEFT * 4.2 + UP * 1.0)
        years = NumberLine(
            x_range=[2005, 2016, 1],
            length=5.8,
            color=muted,
            stroke_width=2,
            include_ticks=True,
        ).move_to(LEFT * 3.65 + DOWN * 0.35)
        year_labels = VGroup(
            *[
                label(str(year), 16).move_to(years.n2p(year) + DOWN * 0.24)
                for year in (2005, 2016)
            ]
        )
        year_caption = label("years represented", 18).next_to(years, DOWN, buff=0.52)

        feature_names = [
            "Depth",
            "Climate SST",
            "Mean temperature",
            "SSTA",
            "SSTA DHW",
            "TSA",
            "TSA DHW",
            "Wind speed",
        ]
        feature_labels = VGroup(
            *[label(name, 19, color) for name, color in zip(
                feature_names,
                [blue, gold, gold, red, red, accent, accent, blue],
            )]
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        feature_labels.move_to(RIGHT * 1.4 + DOWN * 0.15)
        vector_entries = Text(
            "x₁\nx₂\nx₃\nx₄\nx₅\nx₆\nx₇\nx₈",
            font_size=21,
            line_spacing=0.5,
            color=white,
            font="DejaVu Sans",
        ).move_to(RIGHT * 4.3 + DOWN * 0.15)
        left_bracket_x = vector_entries.get_left()[0] - 0.12
        right_bracket_x = vector_entries.get_right()[0] + 0.12
        top_y = vector_entries.get_top()[1] + 0.08
        bottom_y = vector_entries.get_bottom()[1] - 0.08
        vector_brackets = VGroup(
            Line([left_bracket_x + 0.1, top_y, 0], [left_bracket_x, top_y, 0], color=white),
            Line([left_bracket_x, top_y, 0], [left_bracket_x, bottom_y, 0], color=white),
            Line([left_bracket_x, bottom_y, 0], [left_bracket_x + 0.1, bottom_y, 0], color=white),
            Line([right_bracket_x - 0.1, top_y, 0], [right_bracket_x, top_y, 0], color=white),
            Line([right_bracket_x, top_y, 0], [right_bracket_x, bottom_y, 0], color=white),
            Line([right_bracket_x, bottom_y, 0], [right_bracket_x - 0.1, bottom_y, 0], color=white),
        )
        vector = VGroup(vector_entries, vector_brackets)
        vector_caption = label("8 predictors", 19, accent).next_to(vector, DOWN, buff=0.18)
        arrow = Arrow(
            feature_labels.get_right() + RIGHT * 0.12,
            vector.get_left() + LEFT * 0.12,
            color=muted,
            buff=0.08,
        )
        footnote = label("Illustrative feature vector — not a raw observation", 16)
        footnote.to_edge(DOWN, buff=0.25)
        self.play(FadeIn(title), FadeIn(count_group), run_time=0.8)
        self.play(Create(years), FadeIn(year_labels), FadeIn(year_caption), run_time=1.0)
        self.play(
            LaggedStart(*[FadeIn(item, shift=RIGHT * 0.1) for item in feature_labels], lag_ratio=0.08),
            run_time=1.2,
        )
        self.play(GrowArrow(arrow), Write(vector), FadeIn(vector_caption), run_time=1.2)
        self.play(FadeIn(footnote), run_time=0.5)
        self.wait(5)
        self.play(
            FadeOut(VGroup(title, count_group, years, year_labels, year_caption, feature_labels, vector, vector_caption, arrow, footnote)),
            run_time=0.8,
        )

        # 3. Comparison setup
        title = heading("Three models, one chronological test", 32).to_edge(UP, buff=0.6)
        split = VGroup(
            label("2005–2015", 27, blue),
            label("2,201 training observations", 20, muted),
            Arrow(LEFT, RIGHT, color=muted, buff=0.05, stroke_width=3),
            label("2016", 27, gold),
            label("193 test observations", 20, muted),
        ).arrange(RIGHT, buff=0.25)
        split.move_to(UP * 1.55)
        cards = VGroup(
            VGroup(
                label("Median baseline", 22, gold),
                label("training-set median", 18),
            ),
            VGroup(
                label("Linear regression", 22, blue),
                label("linear predictor", 18),
            ),
            VGroup(
                label("Random forest v1", 22, accent),
                label("tree ensemble", 18),
            ),
        )
        for card in cards:
            card.arrange(DOWN, buff=0.22)
            card.add(
                SurroundingRectangle(
                    card,
                    color=muted,
                    buff=0.28,
                    corner_radius=0.12,
                    stroke_width=1.5,
                )
            )
        cards.arrange(RIGHT, buff=0.38).move_to(DOWN * 0.15)

        flow_labels = [
            label("8 environmental predictors", 18, blue),
            label("model", 18, accent),
            label("estimated bleaching", 18, gold),
        ]
        flow_boxes = VGroup()
        for text in flow_labels:
            box = SurroundingRectangle(text, color=muted, buff=0.2, corner_radius=0.1)
            flow_boxes.add(VGroup(box, text))
        flow_boxes.arrange(RIGHT, buff=0.8).move_to(DOWN * 1.35)
        flow_arrows = VGroup(
            *[
                Arrow(left.get_right(), right.get_left(), color=muted, buff=0.12, stroke_width=2)
                for left, right in zip(flow_boxes, list(flow_boxes)[1:])
            ]
        )
        metric = Text("MAE = (1/n) Σ |yᵢ − ŷᵢ|", color=white, font_size=34, font="DejaVu Sans")
        metric.move_to(DOWN * 2.45)
        metric_caption = label("Mean absolute error: average absolute prediction error", 19)
        metric_caption.next_to(metric, DOWN, buff=0.15)
        self.play(FadeIn(title), FadeIn(split), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(card, shift=UP * 0.15) for card in cards], lag_ratio=0.2), run_time=1.2)
        self.play(
            LaggedStart(*[Create(box) for box in flow_boxes], lag_ratio=0.2),
            run_time=1.2,
        )
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in flow_arrows], lag_ratio=0.25), run_time=0.8)
        self.play(Write(metric), FadeIn(metric_caption), run_time=1.2)
        self.wait(5)
        self.play(FadeOut(VGroup(title, split, cards, flow_boxes, flow_arrows, metric, metric_caption)), run_time=0.8)

        # 4. Saved 2016 test-set results
        title = heading("On the 2016 test set, simpler was better", 31).to_edge(UP, buff=0.45)
        chart_title = label("Mean absolute error (MAE) · lower is better", 20, muted)
        chart_title.next_to(title, DOWN, buff=0.2)
        axis = NumberLine(
            x_range=[0, 12, 2],
            length=8.2,
            color=muted,
            stroke_width=2,
        ).move_to(DOWN * 1.7 + RIGHT * 0.65)
        axis_numbers = VGroup(
            *[
                label(str(value), 16).move_to(axis.n2p(value) + DOWN * 0.24)
                for value in range(0, 13, 2)
            ]
        )
        axis_label = label("MAE (percentage points)", 17)
        axis_label.next_to(axis, DOWN, buff=0.58)
        rows = [
            ("Median baseline", 7.3684, gold),
            ("Linear regression", 9.0416, blue),
            ("Random forest v1", 9.7521, accent),
        ]
        bars = VGroup()
        start_x = axis.n2p(0)[0]
        scale = axis.get_length() / 12
        for index, (name, value, color) in enumerate(rows):
            y = 0.9 - index * 0.85
            name_text = label(name, 20, white).move_to(LEFT * 4.65 + UP * y)
            bar = Rectangle(
                width=value * scale,
                height=0.36,
                fill_color=color,
                fill_opacity=0.9,
                stroke_width=0,
            )
            bar.move_to([start_x + value * scale / 2, y, 0])
            value_text = Text(f"{value:.4f}", font_size=19, color=color, font="DejaVu Sans")
            value_text.next_to(bar, RIGHT, buff=0.14)
            bars.add(VGroup(name_text, bar, value_text))
        note = label(
            "Saved results · 193 observations from 2016 · the test set has been examined",
            16,
            muted,
        ).to_edge(DOWN, buff=0.2)
        winner = label("The median baseline had the lowest MAE.", 22, gold)
        winner.move_to(UP * 1.75)
        self.play(FadeIn(title), FadeIn(chart_title), run_time=0.8)
        self.play(Create(axis), FadeIn(axis_numbers), FadeIn(axis_label), run_time=0.8)
        for row in bars:
            self.play(FadeIn(row[0]), GrowFromEdge(row[1], LEFT), FadeIn(row[2]), run_time=0.75)
        self.play(FadeIn(winner, shift=UP * 0.1), FadeIn(note), run_time=0.8)
        self.wait(5.5)
        self.play(FadeOut(VGroup(title, chart_title, axis, axis_numbers, axis_label, bars, winner, note)), run_time=0.8)

        # 5. Limitations and careful interpretation
        title = heading("What this result does — and does not — say", 31).to_edge(UP, buff=0.55)
        limitations = VGroup(
            VGroup(
                label("Repeated sites", 23, gold),
                label("22 Site_IDs appear in both periods.", 18, white),
            ),
            VGroup(
                label("Unresolved data questions", 23, blue),
                label("ClimSST = 262.15 occurs 187 times; meaning unresolved.", 17, white),
            ),
            VGroup(
                label("No independent regional validation", 23, red),
                label("A temporal split does not establish spatial generalization.", 17, white),
            ),
        )
        for item in limitations:
            item.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        limitations.arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        limitations.move_to(ORIGIN + DOWN * 0.05)
        caution = Text(
            "An observational prototype — not a forecast or early-warning system.",
            font_size=21,
            color=accent,
            font="DejaVu Sans",
        ).to_edge(DOWN, buff=0.55)
        self.play(FadeIn(title), run_time=0.7)
        for item in limitations:
            self.play(FadeIn(item, shift=RIGHT * 0.15), run_time=0.8)
        self.play(FadeIn(caution), run_time=0.8)
        self.wait(7)
        self.play(FadeOut(VGroup(title, limitations, caution)), run_time=1.0)
